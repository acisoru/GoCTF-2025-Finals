from flask import Flask, render_template, request, Response
from markupsafe import Markup
from lxml import etree
import os

app = Flask(__name__, static_folder="static", template_folder="templates")

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/healthz")
def health():
    return {"status": "ok"}

@app.post("/render")
def render():
    """
    Accepts multipart/form-data:
      - plan: XML (optional, default used if not provided)
      - skin: XSL (optional, default used if not provided)
    Query:
      - raw=1 -> return transform result as text/plain
    """
    # Load plan XML
    plan_file = request.files.get("plan")
    skin_file = request.files.get("skin")

    if plan_file and plan_file.filename:
        xml_bytes = plan_file.read()
    else:
        with open(os.path.join("data", "default_plan.xml"), "rb") as f:
            xml_bytes = f.read()

    if skin_file and skin_file.filename:
        xsl_bytes = skin_file.read()
    else:
        with open(os.path.join("data", "default_skin.xsl"), "rb") as f:
            xsl_bytes = f.read()

    try:
        # Parse XML and XSL
        # Disable XXE in XML parser (not the focus of the task)
        xml_parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
        xml_doc = etree.XML(xml_bytes, parser=xml_parser)

        # Access control: NO NETWORK, but FILE READ ALLOWED (buggy policy)
        ac = etree.XSLTAccessControl(read_file=True, write_file=False, read_network=False, write_network=False)
        xsl_doc = etree.XML(xsl_bytes)  # XSLT parser ignores XMLParser flags
        transform = etree.XSLT(xsl_doc, access_control=ac)

        result = transform(xml_doc)
        output = str(result)
    except Exception as e:
        # Return the error to the UI to make the challenge debuggable
        output = f"<pre class='error'>Ошибка визуализации: {e}</pre>"
        status = 400
    else:
        status = 200

    # raw mode: return plain transform result (useful for automation)
    if request.args.get("raw") == "1":
        return Response(output, status=status, mimetype="text/plain")

    return render_template("rendered.html", content=Markup(output)), status


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
