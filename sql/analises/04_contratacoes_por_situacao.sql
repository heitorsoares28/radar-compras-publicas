-- =====================================================
-- Projeto: Radar de Compras Públicas
-- Análise: Contratações por situação
-- Camada: Silver
-- Plataforma: Google BigQuery
-- =====================================================

SELECT
    situacao_compra,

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
    situacao_compra

ORDER BY
    quantidade_contratacoes DESC;