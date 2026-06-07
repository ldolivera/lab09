import json
import sys


# ── Entrada ──────────────────────────────────────────────────

def ler_registros(caminho: str) -> list[dict]:
    """Lê notas.txt e retorna uma lista de dicionários {nome, nota}."""
    registros = []
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            for numero, linha in enumerate(f, start=1):
                registro = _parsear_linha(linha.strip(), numero)
                if registro:
                    registros.append(registro)
    except FileNotFoundError:
        print(f'Erro: arquivo "{caminho}" não encontrado.')
    return registros


def _parsear_linha(linha: str, numero: int) -> dict | None:
    """Converte 'Nome: nota' em {'nome': ..., 'nota': ...}. Retorna None se inválido."""
    try:
        partes = linha.split(":")
        if len(partes) != 2:
            raise ValueError("formato esperado: Nome: nota")
        nome = partes[0].strip()
        nota = float(partes[1].strip())
        if not (0.0 <= nota <= 10.0):
            raise ValueError(f"nota {nota} fora do intervalo 0–10")
        return {"nome": nome, "nota": nota}
    except ValueError as e:
        print(f"Linha {numero} ignorada: {e}")
        return None


# ── Processamento ─────────────────────────────────────────────

def calcular_estatisticas(registros: list[dict]) -> dict:
    """Retorna média, maior nota, menor nota e total de alunos.

    Implementado com loop explícito (sem sum/max/min built-ins),
    conforme solicitado na Lacuna 3.1.
    """
    notas = [r["nota"] for r in registros]

    total = len(notas)
    acumulador = 0.0
    maior = notas[0]
    menor = notas[0]

    for n in notas:
        acumulador += n
        if n > maior:
            maior = n
        if n < menor:
            menor = n

    return {
        "media": acumulador / total,
        "maior": maior,
        "menor": menor,
        "total": total,
    }


def classificar_aluno(nota: float) -> str:
    """Retorna o status do aluno conforme a nota (operador ternário — Lacuna 4.1)."""
    return (
        "Aprovado" if nota >= 7.0
        else "Recuperação" if nota >= 5.0
        else "Reprovado"
    )


# ── Saída ─────────────────────────────────────────────────────

def imprimir_relatorio(registros: list[dict], stats: dict) -> None:
    """Imprime o relatório no terminal, ordenado por nota decrescente."""
    linha = "=" * 42
    print(linha)
    print("     RELATÓRIO DE NOTAS — TURMA 2026.1")
    print(linha)
    print(f"{'ALUNO':<22} {'NOTA':>5}  STATUS")
    print("-" * 42)

    for r in sorted(registros, key=lambda x: x["nota"], reverse=True):
        print(f"{r['nome']:<22} {r['nota']:>5.1f}  {r['status']}")

    print("-" * 42)
    print(
        f"Média: {stats['media']:.2f}   "
        f"Maior: {stats['maior']:.1f}   "
        f"Menor: {stats['menor']:.1f}"
    )
    print(linha)

    # Desafio B — histograma de faixas
    _imprimir_histograma(registros)


def _imprimir_histograma(registros: list[dict]) -> None:
    """Imprime contagem de alunos por faixa de nota (Desafio B)."""
    faixas = {"0–4": 0, "5–6": 0, "7–8": 0, "9–10": 0}

    for r in registros:
        n = r["nota"]
        if n <= 4.0:
            faixas["0–4"] += 1
        elif n <= 6.0:
            faixas["5–6"] += 1
        elif n <= 8.0:
            faixas["7–8"] += 1
        else:
            faixas["9–10"] += 1

    print("\n  Histograma por faixa:")
    for faixa, qtd in faixas.items():
        barra = "█" * qtd
        print(f"  {faixa:>5}: {barra} ({qtd})")
    print()


def salvar_relatorio(
    registros: list[dict], stats: dict, destino: str
) -> None:
    """Serializa os dados para JSON e salva no arquivo destino.

    Usa sort_keys=True para garantir ordem alfabética das chaves
    em qualquer versão do Python (Lacuna 6.1).
    """
    payload = {
        "turma": "2026.1",
        "estatisticas": stats,
        "alunos": registros,
    }
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(f'Relatório salvo em "{destino}".')


# ── Desafio C — verificação automática ────────────────────────

def verificar_relatorio(caminho_json: str) -> bool:
    """Lê o JSON gerado, recalcula a média e compara com o valor salvo.

    Retorna True se os valores baterem dentro de uma tolerância de 0.01.
    """
    try:
        with open(caminho_json, "r", encoding="utf-8") as f:
            dados = json.load(f)

        media_salva = dados["estatisticas"]["media"]
        notas = [a["nota"] for a in dados["alunos"]]
        media_calculada = sum(notas) / len(notas)

        ok = abs(media_salva - media_calculada) <= 0.01
        status = "✓ OK" if ok else "✗ DIVERGÊNCIA"
        print(
            f"Verificação: média salva={media_salva:.4f}, "
            f"recalculada={media_calculada:.4f} → {status}"
        )
        return ok
    except FileNotFoundError:
        print(f'Erro: arquivo "{caminho_json}" não encontrado.')
        return False


# ── Ponto de entrada ──────────────────────────────────────────

if __name__ == "__main__":
    # Desafio A — argumento de linha de comando
    caminho = sys.argv[1] if len(sys.argv) > 1 else "notas.txt"

    dados = ler_registros(caminho)
    if not dados:
        sys.exit("Nenhum registro válido encontrado.")

    for r in dados:
        r["status"] = classificar_aluno(r["nota"])

    stats = calcular_estatisticas(dados)
    imprimir_relatorio(dados, stats)
    salvar_relatorio(dados, stats, "relatorio.json")
    verificar_relatorio("relatorio.json")