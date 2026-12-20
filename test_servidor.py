"""Testes locais. Usam dados fictícios e não precisam de chave ou rede."""
import unittest
from unittest.mock import AsyncMock, patch
import httpx
from mcp.server.fastmcp.exceptions import ToolError
import servidor as s


class Dados(unittest.IsolatedAsyncioTestCase):
    async def test_ferramentas(self):
        ts = await s.mcp.list_tools()
        self.assertEqual({t.name for t in ts}, {"consultar_cobertura", "listar_temas", "listar_publicacoes", "obter_entendimento", "buscar_jurisprudencia", "consultar_novidades", "consultar_status_atualizacao", "consultar_pendencias", "comparar_atualizacoes"})
        self.assertTrue(all(t.annotations.readOnlyHint and not t.annotations.destructiveHint for t in ts))

    async def test_detalhe(self):
        item = {"id": "TCU-1", "texto": "Texto", "arquivo_fonte": "interno", "chave_tese": "interno",
                "urls_decisao": ["https://www.tcees.tc.br/x", "https://exemplo.org", "file:///arquivo", "https://tcu.gov.br.exemplo.org"]}
        with patch.object(s, "_consultar", AsyncMock(return_value=item)) as consultar:
            d = await s.obter_entendimento("TCU-PDF-Informativo de Licitações e Contratos-537-1")
            self.assertEqual(d, {"id":"TCU-1", "texto":"Texto", "urls_decisao":["https://www.tcees.tc.br/x"]})
            self.assertIn("%20", consultar.await_args.args[0])
            self.assertIn("%C3%A7", consultar.await_args.args[0])

    async def test_parametros(self):
        with patch.object(s, "_consultar", AsyncMock()) as consultar:
            for valor in ["", "../rota", "a?b", "http://x", "a/b", "%20"]:
                with self.assertRaises(ToolError):
                    await s.obter_entendimento(valor)
            for filtros in [dict(limite=21),dict(pagina=0),dict(consulta="a"*501),dict(ano_inicio=2026,ano_fim=2025),dict(data_publicacao_fim="2025-02-31")]:
                with self.assertRaises(ToolError):
                    await s.buscar_jurisprudencia(**filtros)
            with self.assertRaises(ToolError):
                await s.listar_publicacoes(limite=300)
            consultar.assert_not_called()

    async def test_cobertura(self):
        dado = {"registros":3, "series":[{"serie":"A","arquivo":"interno"}],
                "ultima_verificacao":{"estado":"erro","mensagem":"interno"},"modelo":"interno"}
        with patch.object(s,"_consultar",AsyncMock(return_value=dado)):
            obj = await s.consultar_cobertura()
            self.assertNotIn("interno",str(obj))
            self.assertEqual(obj["ultima_verificacao"],{"estado":"erro"})

    async def test_busca(self):
        with patch.object(s, "_consultar", AsyncMock(return_value={"resultados":[{"id":"X","referencias":[{"id":"X","restrito":1}]}]})) as consultar:
            saida = await s.buscar_jurisprudencia("dados", publicador="TCU", limite=1)
            self.assertNotIn("restrito",str(saida))
            self.assertEqual(consultar.await_args.kwargs["corpo"],dict(consulta="dados",publicador="TCU",limite=1,pagina=1,agrupar=True,modo="hibrido"))

    async def test_limite(self):
        with patch.object(s,"_orcamento",s.deque()):
            for _ in range(36):
                s._limitar()
            with self.assertRaises(ToolError):
                s._limitar()


class Transporte(unittest.IsolatedAsyncioTestCase):
    async def test_site_publico(self):
        pre = {"origin":s.PAGINA, "access-control-request-method":"POST",
               "access-control-request-headers":"content-type,mcp-protocol-version"}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=s.app),base_url="http://127.0.0.1:8110") as c:
            r = await c.options(s.ROTA, headers=pre)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.headers["access-control-allow-origin"], s.PAGINA)
            self.assertNotIn("access-control-allow-credentials", r.headers)
            r = await c.options(s.ROTA,headers={**pre,"origin":"https://example.org"})
            self.assertNotIn("access-control-allow-origin", r.headers)
            r = await c.options(s.ROTA,headers={**pre,"access-control-request-headers":"authorization"})
            self.assertEqual(r.status_code, 400)

    async def test_http(self):
        async with s.mcp.session_manager.run(), httpx.AsyncClient(
            transport=httpx.ASGITransport(app=s.app),base_url="http://127.0.0.1:8110"
        ) as c:
            self.assertEqual((await c.get(s.ROTA, headers={"accept":"text/html"})).status_code,200)
            self.assertEqual((await c.get(s.ROTA)).status_code,405)
            self.assertEqual((await c.delete(s.ROTA)).status_code,405)
            self.assertEqual((await c.post(s.RAIZ+"/api")).status_code,404)
            self.assertEqual((await c.post(s.ROTA,content=b"x"*17000)).status_code,413)
            self.assertEqual((await c.post(s.ROTA,json={},headers={"origin":"https://exemplo.org"})).status_code,403)
            for headers in ({}, {"origin":s.PAGINA}):
                r = await c.post(s.ROTA,headers={**headers,"accept":"application/json, text/event-stream"},
                           json={"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}})
                self.assertEqual(r.status_code,200)
                if headers:
                    self.assertEqual(r.headers["access-control-allow-origin"],s.PAGINA)
                tools = r.json()["result"]["tools"]
                self.assertEqual(len(tools),9)
                self.assertTrue(all(t.get("outputSchema") for t in tools))


if __name__=="__main__":
    unittest.main()
