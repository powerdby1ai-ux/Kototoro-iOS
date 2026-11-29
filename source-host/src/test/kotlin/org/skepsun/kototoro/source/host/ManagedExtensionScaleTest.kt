package org.skepsun.kototoro.source.host

import kotlinx.coroutines.runBlocking
import org.junit.jupiter.api.Assertions.*
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.io.TempDir
import org.skepsun.kototoro.core.source.SourceProtocolJson
import java.nio.file.Files
import java.nio.file.Path
import java.util.concurrent.CyclicBarrier
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

class ManagedExtensionScaleTest {
    @TempDir lateinit var directory: Path

    @Test
    fun managedPackagesReopenAtEachSizeAndRecoverFromOneDamagedJar() = runBlocking {
        val fixture = JarFixture(directory)
        val incoming = Files.createDirectories(directory.resolve("incoming"))
        fun open(): SourceHostSession {
            val loader = fixture.compatibilityLoader()
            return SourceHostSession.open(SourceHostConfig("fixture"), directory, object : SourceHostPlatform {
                override fun initialize(): ClassLoader = loader
                override fun close() = loader.close()
            })
        }
        suspend fun SourceHostSession.manage(request: HostManagementRequest): HostManagementResult =
            SourceProtocolJson.decodeFromString(exchange(SourceProtocolJson.encodeToString(request)))
        val listing = HostManagementRequest(1, "list")
        val requests = mutableListOf<HostManagementRequest>()
        for (count in listOf(1, 5, 15, 30, 50)) {
            open().use { session ->
                for (index in requests.size + 1..count) {
                    val jar = fixture.sourceJar("Source$index", "${index}L", "fixture.source$index")
                    val identity = fixture.identity(jar)
                    val path = Files.copy(jar, incoming.resolve(jar.fileName))
                    val request = HostManagementRequest(1, "install", path.toString(), identity.sha256,
                        identity.packageName, identity.versionCode, "MIHON")
                    session.manage(request)
                    requests += request
                }
            }
            open().use { session ->
                val installed = session.manage(listing).installed
                assertEquals(count, installed.size)
                assertEquals((1..count).map { "MIHON_$it" }.toSet(), installed.flatMap { it.sourceIds }.toSet())
            }
        }
        val config = SourceHostManagement.readInstalled(directory)
        fixture.compatibilityLoader().use { loader ->
            MihonJarRegistry(loader).use { registry ->
                config.jars.forEach { registry.load(directory.resolve(it.path), it.identity) }
                val workers = Executors.newFixedThreadPool(4)
                try {
                    val ready = CyclicBarrier(4)
                    val calls = (1..4).map { index ->
                        workers.submit<Long> {
                            registry.withSource("MIHON_$index") { source ->
                                ready.await(10, TimeUnit.SECONDS)
                                source.javaClass.getMethod("getId").invoke(source) as Long
                            }
                        }
                    }
                    assertEquals(listOf(1L, 2L, 3L, 4L), calls.map { it.get(20, TimeUnit.SECONDS) })
                } finally { workers.shutdownNow() }
            }
        }
        Files.write(directory.resolve(config.jars.first().path), byteArrayOf(1, 2, 3))
        open().use { session ->
            val rows = session.manage(listing).installed
            assertEquals(49, rows.count { it.loadFailure == null })
            assertEquals(requests.first().packageName, rows.single { it.loadFailure != null }.packageName)
            val repaired = session.manage(requests.first()).installed
            assertEquals(50, repaired.count { it.loadFailure == null })
        }
        open().use { assertEquals(50, it.manage(listing).installed.count { row -> row.sourceIds.size == 1 }) }
    }
}
