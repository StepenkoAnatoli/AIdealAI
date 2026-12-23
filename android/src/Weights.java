package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Locale;
import java.util.concurrent.CancellationException;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/** Only these four signed-off-by-hash files are ever passed to native code. */
final class Weights {
    static final Weights[] ALL = {
        // Each file at a fixed commit (checked 23 December 2026 to hold exactly this size and SHA-256), so a
        // re-upload upstream cannot break the pinned hash in an APK already installed.
        new Weights("0.6B", "unsloth", "50968a4468ef4233ed78cd7c3de230dd1d61a56b", 396705472L, "ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a"),
        new Weights("1.7B", "unsloth", "d7f544eead698dbd1f15126ef60b45a1e1933222", 1107409472L, "b139949c5bd74937ad8ed8c8cf3d9ffb1e99c866c823204dc42c0d91fa181897"),
        new Weights("4B-Instruct-2507", "unsloth", "a06e946bb6b655725eafa393f4a9745d460374c9", 2497281120L, "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597"),
        new Weights("8B", "Qwen", "7c41481f57cb95916b40956ab2f0b139b296d974", 5027783488L, "d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785")
    };
    final String label, name, url, hash;
    final long size;
    Weights(String variant, String owner, long size, String hash) { this(variant, owner, "main", size, hash); }
    Weights(String variant, String owner, String revision, long size, String hash) {
        label = "Qwen3 " + variant.split("-")[0];
        String base = owner.isEmpty() ? variant : "Qwen3-" + variant;
        name = base+"-Q4_K_M.gguf";
        url = "https://huggingface.co/"+owner+"/"+base+"-GGUF/resolve/"+revision+"/"+name;
        this.hash = hash;
        this.size = size;
    }
    String space() { return String.format(Locale.US, "%.2f GB", size/1e9); }
    File file(File dir) { return new File(dir, name); }
    File partial(File dir) { return new File(dir, name+".part"); }
    boolean ready(File dir) { return file(dir).isFile() && file(dir).length()==size; }
    private static void check(BooleanSupplier stop) {
        if (stop.getAsBoolean()) throw new CancellationException();
    }
    boolean valid(File source, BooleanSupplier stop, Consumer<String> progress) throws IOException {
        if (source.length()!=size) return false;
        MessageDigest md;
        try { md=MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException ex) { throw new AssertionError(ex); }
        try (InputStream in = new FileInputStream(source)) {
            byte[] buffer = new byte[256*1024];
            long total=0, last=-1;
            for (int n; (n=in.read(buffer))!=-1;) {
                check(stop);
                md.update(buffer,0,n);
                total+=n;
                long pct=100*total/size;
                if (pct!=last) {progress.accept("Checking weights · "+pct+"%"); last=pct;}
            }
        }
        StringBuilder hex=new StringBuilder();
        for (byte b: md.digest()) hex.append(String.format(Locale.ROOT,"%02x",b&255));
        return hash.equals(hex.toString());
    }
    // Deliberately sends no app content, prompts, cookies or credentials.
    HttpURLConnection connect(long offset) throws IOException {
        URL location = new URL(url);
        for (int hops=0;hops<7;hops++) {
            if (!"https".equals(location.getProtocol())) throw new IOException("Insecure download redirect.");
            HttpURLConnection c=(HttpURLConnection)location.openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(15000);
            c.setReadTimeout(30000);
            c.setRequestProperty("Accept-Encoding","identity");
            if (offset>0) c.setRequestProperty("Range","bytes="+offset+"-");
            try {
                int code=c.getResponseCode();
                if (code==200) return c;
                if (code==206 && ("bytes "+offset+"-"+(size-1)+"/"+size).equals(c.getHeaderField("Content-Range"))) return c;
                String target=c.getHeaderField("Location");
                if (code<300 || code>=400 || target==null) throw new IOException("Model download failed (HTTP "+code+").");
                location=new URL(location,target);
            } catch (IOException error) { c.disconnect(); throw error; }
            c.disconnect();
        }
        throw new IOException("Too many redirects.");
    }
    File install(File dir, BooleanSupplier stop, Consumer<String> progress) throws IOException {
        File dest=file(dir), temp=partial(dir);
        if (ready(dir)) {
            if (valid(dest,stop,progress)) return dest;
            if (!dest.delete()) throw new IOException("Remove the damaged model first.");
        }
        if (temp.length()>size && !temp.delete()) throw new IOException("Remove the partial file first.");
        long from=temp.length();
        if (from<size) {
            if (dir.getUsableSpace()<size-from+128000000L) throw new IOException("Free space needed for "+space()+" model.");
            progress.accept("Connecting to Hugging Face…");
            HttpURLConnection c=connect(from);
            try {
                if (c.getResponseCode()==200) from=0;
                try (InputStream in=c.getInputStream(); OutputStream out=new FileOutputStream(temp,from>0)) {
                    transfer(in,out,from,stop,progress);
                }
            } finally { c.disconnect(); }
        }
        if (!valid(temp,stop,progress)) {
            if (!temp.delete()) throw new IOException("Could not remove incomplete file.");
            throw new IOException("Model checksum mismatch. Download it again.");
        }
        check(stop);
        if (!temp.renameTo(dest)) throw new IOException("Cannot save the model.");
        return dest;
    }
    void transfer(InputStream in, OutputStream out, long total, BooleanSupplier stop, Consumer<String> progress) throws IOException {
        byte[] block=new byte[128*1024];
        long last=-1;
        for (int n; (n=in.read(block))!=-1;) {
            check(stop);
            if (total+n>size) throw new IOException("Unexpected model size.");
            out.write(block,0,n);
            total+=n;
            long pct=total*100/size;
            if (pct!=last) { progress.accept("Downloading "+space()+" · "+pct+"%"); last=pct; }
        }
        if (total!=size) throw new IOException("Interrupted. Tap download to resume.");
    }
}
