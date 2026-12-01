import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.zip.ZipFile;

/** Link every converted source class against the same libraries as the iOS host, without running source code. */
public class VerifySourceClasses {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) throw new IllegalArgumentException("Usage: VerifySourceClasses <jvm-runtime>");
        Path runtime = Path.of(args[0]);
        List<URL> libs;
        try (var files = Files.list(runtime.resolve("lib"))) {
            libs = files.filter(path -> path.toString().endsWith(".jar")).sorted().map(path -> {
                try { return path.toUri().toURL(); }
                catch (Exception error) { throw new RuntimeException(error); }
            }).toList();
        }
        List<Path> jars;
        try (var files = Files.list(runtime.resolve("sources"))) {
            jars = files.filter(path -> path.toString().endsWith(".jar")).sorted().toList();
        }
        if (jars.size() != 10) throw new IllegalStateException("Expected ten bundled source JARs, found " + jars.size());

        int linked = 0;
        int failed = 0;
        try (var parent = new URLClassLoader(libs.toArray(URL[]::new), ClassLoader.getPlatformClassLoader())) {
            for (Path jar : jars) {
                try (var loader = new URLClassLoader(new URL[]{jar.toUri().toURL()}, parent);
                     var zip = new ZipFile(jar.toFile())) {
                    for (var entry : java.util.Collections.list(zip.entries())) {
                        if (!entry.getName().endsWith(".class")) continue;
                        String name = entry.getName().replace('/', '.').replaceAll("\\.class$", "");
                        try {
                            Class.forName(name, false, loader).getDeclaredMethods();
                            linked++;
                        } catch (ClassNotFoundException | LinkageError error) {
                            failed++;
                            String message = error.toString().lines().findFirst().orElse(error.getClass().getName());
                            System.err.println("VERIFY FAIL " + jar.getFileName() + " " + name + ": " + message);
                        }
                    }
                }
            }
        }
        System.out.println("SOURCE BYTECODE jars=" + jars.size() + " linked=" + linked + " failed=" + failed);
        if (failed != 0) System.exit(1);
    }
}
