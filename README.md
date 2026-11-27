# Paper Bilingual Figure Audit

A reusable agent skill for translating scientific manuscripts and supporting information into Traditional Chinese with exact English paragraphs, original figures, interactive offline HTML, and coverage checks.

## 使用方式

在 ChatGPT 中安裝 Scientific Paper Bilingual Reader Plugin，或將 `skills/paper-bilingual-figure-audit/` 加入支援 SKILL.md 的 agent 環境。上傳論文及 SI，要求使用此 Skill 全文翻譯。腳本只負責擷取與組裝，翻譯及科學查核由 agent 執行。

## Local demonstration

Python 3.10+ is recommended. From the repository root:

```bash
cd skills/paper-bilingual-figure-audit
python -m pip install python-docx
python scripts/extract_docx.py MS.docx --role ms --out extracted_ms.json --assets work/ms
python scripts/build_reader.py examples/demo_reader.json -o demo_reader.html
```

Open the generated HTML in a browser. For real manuscripts, translate and verify extracted content against the source, then assemble a filled JSON according to `references/reader-json-spec.md`. PDF extraction is handled by the agent's PDF tooling, not the DOCX extractor.

## Version and limitations

v0.1.0 is reconstructed from the recovered original workflow; supporting scripts are reimplemented. The demo contains synthetic example text, not research data. Real-paper end-to-end validation is still needed. No private manuscripts or credentials are included.

See `LICENSE` for licensing.
