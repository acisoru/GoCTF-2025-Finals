## Технические детали баги

- Используется `lxml.etree.XSLT` с `XSLTAccessControl(read_file=True, read_network=False)`.
- Это выглядит «безопаснее», чем по умолчанию, но открывает LFI: `document('file:///path')`.
- В XSLT 1.0 нельзя читать «сырой текст» (нужен Saxon/XSLT 2.0 `unparsed-text()`). Поэтому флаг записан в XML (`/app/secret/flag.xml`) на старте контейнера.
- XML-parser для входного плана закрыт от XXE (`resolve_entities=False, no_network=True`), чтобы фокус оставался на XSLT.
