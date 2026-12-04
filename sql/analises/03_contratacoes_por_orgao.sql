-- =====================================================
-- Projeto: Radar de Compras Públicas
-- Análise: Contratações por órgão público
-- Camada: Silver
-- Plataforma: Google BigQuery
-- =====================================================

SELECT
    orgao_razao_social,

    COUNT(*) AS quantidade_contratacoes,

    ROUND(
        SUM(valor_total_estimado), 2
    ) AS total_estimado,

    ROUND(
        SUM(valor_total_homologado), 2
    ) AS total_homologado

FROM
    `radar-compras-publicas.silver.contratacoes`

GROUP BY
    orgao_razao_social

ORDER BY
    total_homologado DESC

LIMIT 10;