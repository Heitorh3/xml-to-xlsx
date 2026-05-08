from pathlib import Path
from xml.etree import ElementTree as ET

NS = "http://www.abrasf.org.br/nfse.xsd"


def _tag(name: str) -> str:
    return f"{{{NS}}}{name}"


def _text(element, *path: str) -> str:
    node = element
    for part in path:
        node = node.find(_tag(part))
        if node is None:
            return ""
    return (node.text or "").strip()


def _cnpj_cpf(element) -> str:
    if element is None:
        return ""
    doc = element.find(_tag("CpfCnpj"))
    if doc is None:
        return ""
    return _text(doc, "Cnpj") or _text(doc, "Cpf")


def parse_nfse(xml_path: Path) -> dict:
    root = ET.parse(xml_path).getroot()

    inf = root.find(_tag("InfNfse"))
    if inf is None:
        raise ValueError(f"InfNfse não encontrado em {xml_path.name}")

    valores_nfse = inf.find(_tag("ValoresNfse"))
    prestador = inf.find(_tag("PrestadorServico"))
    dcl = inf.find(_tag("DeclaracaoPrestacaoServico"))
    inf_dcl = dcl.find(_tag("InfDeclaracaoPrestacaoServico")) if dcl is not None else None
    servico = inf_dcl.find(_tag("Servico")) if inf_dcl is not None else None
    valores_srv = servico.find(_tag("Valores")) if servico is not None else None
    prestador_dcl = inf_dcl.find(_tag("Prestador")) if inf_dcl is not None else None
    tomador = inf_dcl.find(_tag("TomadorServico")) if inf_dcl is not None else None
    rps_id = None
    if inf_dcl is not None:
        rps = inf_dcl.find(_tag("Rps"))
        rps_id = rps.find(_tag("IdentificacaoRps")) if rps is not None else None

    def gv(*path):
        return _text(valores_nfse, *path) if valores_nfse is not None else ""

    def gsrv(*path):
        return _text(valores_srv, *path) if valores_srv is not None else ""

    iss_code = _text(servico, "IssRetido") if servico is not None else ""
    iss_retido = {"1": "Sim", "2": "Não"}.get(iss_code, iss_code)

    return {
        "Número NFS-e": _text(inf, "Numero"),
        "Código Verificação": _text(inf, "CodigoVerificacao"),
        "Data Emissão": _text(inf, "DataEmissao").replace("T", " "),
        "Competência": _text(inf_dcl, "Competencia") if inf_dcl is not None else "",
        "Número RPS": _text(rps_id, "Numero") if rps_id is not None else "",
        "Série RPS": _text(rps_id, "Serie") if rps_id is not None else "",
        "Prestador CNPJ": _cnpj_cpf(prestador_dcl),
        "Prestador Razão Social": _text(prestador, "RazaoSocial") if prestador is not None else "",
        "Prestador Nome Fantasia": _text(prestador, "NomeFantasia") if prestador is not None else "",
        "Tomador CNPJ": _cnpj_cpf(tomador.find(_tag("IdentificacaoTomador")) if tomador is not None else None),
        "Tomador Razão Social": _text(tomador, "RazaoSocial") if tomador is not None else "",
        "Valor Serviços": gsrv("ValorServicos"),
        "Base de Cálculo": gv("BaseCalculo"),
        "Alíquota ISS (%)": gv("Aliquota"),
        "Valor ISS": gv("ValorIss"),
        "ISS Retido": iss_retido,
        "Valor Líquido": gv("ValorLiquidoNfse"),
        "Discriminação": _text(servico, "Discriminacao") if servico is not None else "",
    }
