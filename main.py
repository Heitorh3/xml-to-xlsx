import sys
from pathlib import Path

from nfse.parser import parse_nfse
from nfse.writer import write_xlsx

XML_DIR = Path("docs/xml")
OUTPUT_PATH = Path("docs/nfse.xlsx")


def main():
    xml_files = sorted(XML_DIR.glob("*.xml"))
    if not xml_files:
        print(f"Nenhum arquivo XML encontrado em {XML_DIR}")
        sys.exit(1)

    records = []
    for xml_file in xml_files:
        try:
            records.append(parse_nfse(xml_file))
            print(f"  OK  {xml_file.name}")
        except Exception as e:
            print(f"  ERRO {xml_file.name}: {e}")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    write_xlsx(records, OUTPUT_PATH)
    print(f"\nPlanilha gerada: {OUTPUT_PATH}  ({len(records)} nota(s))")


if __name__ == "__main__":
    main()
