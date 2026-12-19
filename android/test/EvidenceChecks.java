package io.github.stepenkoanatoli.aidealai;
import java.io.*;
import java.util.zip.*;
public class EvidenceChecks {
    static void require(boolean check){if(!check)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        try(ZipFile zip=new ZipFile(args[0])){
            Evidence lab=new Evidence(zip.getInputStream(zip.getEntry("assets/indicators.tsv")));
            require(lab.answer("What is the poverty rate in Israel?").contains("0.4%"));
            require(lab.answer("עוני בישראל").contains("2022"));
            require(lab.answer("Learning poverty in ISR").contains("14.4%"));
            require(lab.answer("Poverty in ABW").contains("No data"));
            require(lab.answer("Poverty in Israel in 1996").contains("exact"));
            require(lab.answer("How do we end poverty in Israel?")==null);
            require(lab.answer("עוני")==null);
            require(lab.answer("What is poverty?")==null);
            require(lab.answer("Poverty in Israel").contains("SI.POV.DDAY"));
            System.out.println("Dated bilingual lookups and missing-data checks passed.");
        }
    }
}
