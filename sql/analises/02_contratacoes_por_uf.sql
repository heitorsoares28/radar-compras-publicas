-- =====================================================
-- Projeto: Radar de Compras Públicas
-- Análise: Contratações e valores por UF
-- Camada: Silver
-- Plataforma: Google BigQuery
-- =====================================================

SELECT
    uf,

    COUNT(*) AS quantidade_contratacoes,

    ROUND(
        SUM(valor_total_estimado), 2
    ) AS total_estimado,

    ROUND(
        SUM(valor_total_homologado), 2
    ) AS total_homologado,

    ROUND(
        SAFE_DIVIDE(
            SUM(valor_total_homologado),
            SUM(SUM(valor_total_homologado)) OVER ()
        ) * 100,
        2
    ) AS participacao_percentual

FROM
    `radar-compras-publicas.silver.contratacoes`

GROUP BY
    uf

ORDER BY
    total_homologado DESC;