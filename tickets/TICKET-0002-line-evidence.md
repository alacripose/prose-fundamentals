# TICKET-0002: a record of another person's words is an evidence surface

Status: open, branch `emb/line-evidence`.

## The report

A family project keeps two files that hold the owner's own words, byte for byte. The gate at pin `40fbb8e0` reads them as prose and refuses them. Their long sentences are her sentences. An agent that shortens them falsifies the record.

## The rule

A file that records another person's words, or a machine's output, byte for byte, is an evidence surface. The gate never counts it as prose, never counts it as a page, and gives it its own number.

## The change

The suffix list grows by one name: `.line.txt`, beside `.out.txt`, `.ocr.txt` and `.session.txt`.

The list grows. No second mechanism is built. The class was named once at the first pin. A third name would be the Rule of Three point, and the class is refactored once at that point, not extended again.

## The proof

The selftest plants a `.line.txt` that carries a semicolon, a dash and a long sentence. It also plants a `.out.txt` transcript.

The selftest holds only when the gate reports no finding for either file and counts the evidence files exactly, at two. The other planted cases still refuse, and the planted page still refuses.

Measured: `state: pass`, `evidence_files: 2`, `page: refused`, zero failed cases.

## The pin

This change lands as its own commit and its own pin. The gate at `40fbb8e0` stays as it is, unedited.
