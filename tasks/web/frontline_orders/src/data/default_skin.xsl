<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" omit-xml-declaration="yes" />
  <xsl:template match="/operation">
    <div class="board">
      <h3>Операция: <span class="accent"><xsl:value-of select="@name"/></span></h3>
      <div class="stats">
        <xsl:for-each select="army">
          <div class="chip">
            <strong><xsl:value-of select="@title"/></strong>
            <span>— <xsl:value-of select="@gear"/></span>
            <em> (боеспособность: <xsl:value-of select="@strength"/>)</em>
          </div>
        </xsl:for-each>
      </div>
      <div class="orders">
        <h4>Приказы:</h4>
        <ul>
          <xsl:for-each select="orders/order">
            <li><code><xsl:value-of select="@time"/></code> — <xsl:value-of select="."/></li>
          </xsl:for-each>
        </ul>
      </div>
      <style>
        .board { font: 14px/1.6 monospace; }
        .accent { color: #f5d06f; }
        .stats { display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0 10px; }
        .chip { border: 1px solid rgba(255,255,255,.2); padding: 6px 10px; border-radius: 999px; }
        .orders ul { margin: 6px 0; padding-left: 18px; }
      </style>
    </div>
  </xsl:template>
</xsl:stylesheet>
