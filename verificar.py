"""Teste de integração sem credenciais. Executar com python verificar.py."""
import argparse
import asyncio
from urllib.request import Request, urlopen

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

PUBLICO = "https://y2ctrp.easypanel.host/juris-tcu-tcees/mcp"


async def verificar(url=PUBLICO, especial=False):
    with urlopen(Request(url,headers={"Accept":"text/html"}),timeout=12) as r:
        assert r.status == 200 and PUBLICO.encode() in r.read()
        print("Guia disponível")
    async with streamable_http_client(url) as (ler, escrever, _):
        async with ClientSession(ler, escrever) as cliente:
            inicio = await cliente.initialize()
            print("MCP", inicio.serverInfo.name, inicio.protocolVersion)
            ferramentas = (await cliente.list_tools()).tools
            assert {t.name for t in ferramentas} == {
                "consultar_cobertura", "listar_temas", "listar_publicacoes", "obter_entendimento", "buscar_jurisprudencia", "consultar_novidades", "consultar_status_atualizacao", "consultar_pendencias", "comparar_atualizacoes"
            }
            assert all(t.annotations.readOnlyHint and not t.annotations.destructiveHint for t in ferramentas)
            print("Nove ferramentas de leitura")

            async def chamar(nome, **argumentos):
                # Não consumir a rajada de requisições do proxy durante a bateria completa.
                await asyncio.sleep(2)
                r = await cliente.call_tool(nome, arguments=argumentos)
                if r.isError or r.structuredContent is None:
                    raise RuntimeError("Falha na ferramenta " + nome)
                return r.structuredContent

            c = await chamar("consultar_cobertura")
            assert c["registros"] == sum(s["registros"] for s in c["series"]) > 0
            print("Cobertura", c["registros"], c["atualizado_em"])
            assert (await chamar("listar_temas"))["temas"]
            assert (await chamar("listar_publicacoes",limite=1))["publicacoes"]
            print("Temas e publicações disponíveis")
            for tribunal in ("TCU","TCE-ES"):
                resultado = await chamar("buscar_jurisprudencia", consulta="qualificação técnica", tribunal=tribunal, limite=1)
                item = resultado["resultados"][0]
                ref = item["referencias"][0]
                assert ref["tribunal_decisao"] == tribunal and ref["url_boletim"]
                detalhe = await chamar("obter_entendimento",id=item["id"])
                assert detalhe["texto"] and detalhe["id"] == item["id"]
                assert not ({"arquivo_pdf","arquivo_fonte","chave_tese"} & detalhe.keys())
                print(tribunal, item["id"], ref["deliberacao"], len(ref["urls_decisao"]), "links")
            from datetime import datetime, timedelta, timezone
            status=await chamar("consultar_status_atualizacao")
            assert status["estado"]=="ok" and status["geracao"]==c["geracao"]
            print("Estado",status["estado"],"cursor",status["cursor"])
            for org,n in (("TCE-ES",140),("TCU",613)):
                d=await chamar("listar_publicacoes",publicador=org,edicao=n)
                assert d["publicacoes"][0]["edicao"]==n
                print(org,n,d["publicacoes"][0]["entendimentos"])
            for f in ({},{"data_referencia_inicio":"2020-01-01"},{"data_publicacao_inicio":"2020-01-01"},{"sem_referencia":True},{"sem_publicacao":True},{"data_coleta_inicio":"2020-01-01"}):
                d=await chamar("buscar_jurisprudencia",publicador="TCE-ES",agrupar=False,limite=1,**f)
                print(f or "TCE-ES",d["total_resultados"])
            fim=datetime.now(timezone(timedelta(hours=-3))).date()
            for n in (7,30):
                d=await chamar("consultar_novidades",data_inicio=(fim-timedelta(days=n-1)).isoformat(),data_fim=fim.isoformat())
                print("Eventos",n,d["contagem"])
            d=await chamar("comparar_atualizacoes",limite=1)
            assert "versoes" in d
            print("Comparação",d["total"])
            p=await chamar("consultar_pendencias",motivo="sem_ano",limite=1)
            print("Sem ano",p["total"])
            x=await chamar("obter_entendimento",id="TCEES-140-1",compacto=True)
            assert "texto" not in x and x["enunciado"] and x["data_publicacao_decisao"]=="2026-11-09"
            assert x["data_referencia"]=="2026-12-17" and not x.get("data_publicacao_boletim")
            print("Modo compacto e separação de datas confirmados")
            if especial:
                for ed in (537,538,539,540):
                    codigo=f"TCU-PDF-Informativo de Licitações e Contratos-{ed}-1"
                    resp=await chamar("obter_entendimento",id=codigo)
                    assert resp["id"] == codigo and resp["texto"]
                print("Quatro identificadores com acentos confirmados")


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--url",default=PUBLICO)
    parser.add_argument("--especial",action="store_true")
    args=parser.parse_args()
    asyncio.run(verificar(args.url,args.especial))
