package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.nio.file.Files;
import java.util.concurrent.CancellationException;

/** Run without a network, model file or Android SDK. */
public final class Checks {
    static void check(boolean ok) { if(!ok) throw new AssertionError(); }
    public static void main(String[] args) throws Exception {
        // Fable's security review of 05cd184: downloads used resolve/main, so a re-upload upstream would break
        // every shipped APK's pinned hash. Each model is fetched at a fixed commit.
        for(Weights w:Weights.ALL)check(w.url.matches("https://huggingface\\.co/[^/]+/[^/]+/resolve/[0-9a-f]{40}/[^/]+\\.gguf"));
        Weights tiny=new Weights("fixture","fixture",3,"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
        File dir=Files.createTempDirectory("aidealai").toFile();
        try {
            Files.write(tiny.partial(dir).toPath(),new byte[]{97,98,99});
            check(tiny.install(dir,()->false,s->{}).equals(tiny.file(dir)));
            check(tiny.ready(dir) && !tiny.partial(dir).exists());
            try {
                tiny.valid(tiny.file(dir), ()->true,s->{});
                throw new AssertionError("verification ignored cancellation");
            } catch(CancellationException expected) {}
            Files.write(tiny.file(dir).toPath(),new byte[]{1,2,3});
            check(!tiny.valid(tiny.file(dir),()->false,s->{}));
            ByteArrayOutputStream out=new ByteArrayOutputStream();
            tiny.transfer(new ByteArrayInputStream(new byte[]{3}),out,2,()->false,s->{});
            check(out.size()==1);
            for(int length:new int[]{0,2,4}) {
                try {
                    tiny.transfer(new ByteArrayInputStream(new byte[length]),out,0,()->false,s->{});
                    throw new AssertionError("accepted wrong length");
                } catch(IOException expected) {}
            }
        } finally {
            Files.deleteIfExists(tiny.file(dir).toPath());
            Files.deleteIfExists(tiny.partial(dir).toPath());
            Files.delete(dir.toPath());
        }
        System.out.println("Model integrity, partial files, resume offsets, cancellation and size checks passed.");
        for (int seed=0;seed<100;seed++) {
            Civilization a=new Civilization(seed),b=new Civilization(seed);
            for (int year=0;year<10;year++) {
                String before=a.status();
                String ballot=a.ballot("Equality");
                check(ballot.equals(a.ballot("Equality")) && a.status().equals(before));
                int policy=(year+seed)%4;
                String actual=a.enact(policy);
                check(actual.equals(b.enact(policy)) && actual.startsWith("Year "+(year+1)));
                for(String name:Civilization.POLICY) check(actual.contains(name));
            }
        }
        Civilization c=new Civilization(42);
        try { c.enact(4); throw new AssertionError("invalid policy"); } catch(IllegalArgumentException expected) {}
        String r=c.enact(2);
        check(r.contains("harm incidents 17, in poverty 133") && r.contains("23 harms, 113 poor"));
        System.out.println("1,000 world steps checked for deterministic replay, forecasts without mutation and four alternatives.");
    }
}
