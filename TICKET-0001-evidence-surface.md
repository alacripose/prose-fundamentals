# TICKET-0001: a machine transcript is an evidence surface

Status: open, branch `emb/evidence-surface`.

## The report

A family project keeps a machine reading of the owner's screenshots in its probe folder. The gate at pin `3de8be73` reads that file as prose and refuses it. The file is a verbatim transcript. Rewriting it, wrapping it, or adding a header would falsify the record it exists to hold.

## The change

The gate counts a machine transcript in its own number. It reads such a file as neither prose nor a page.

The named suffixes are `.out.txt`, `.ocr.txt` and `.session.txt`.

## The proof

The gate's own selftest plants a transcript that carries a semicolon, a dash and a broken request line. The selftest holds only when the gate reports no finding for that file and counts it as one evidence file. The rest of the planted cases still refuse, and the planted page still refuses.

The selftest answered `state: pass`, with `evidence_files: 1` and `page: refused`.

## The pin

This change lands as a new commit. That commit is the new pin. The gate at the old pin stays as it is, unedited.
