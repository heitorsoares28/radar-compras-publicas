-- =====================================================
-- Projeto: Radar de Compras Públicas
-- Análise: Resumo geral das contratações
-- Camada: Silver
-- Plataforma: Google BigQuery
-- =====================================================

SELECT
    COUNT(*) AS total_contratacoes,

    COUNT(DISTINCT numero_controle_pncp) AS contratos_unicos,

    ROUND(
        SUM(valor_total_estimado), 2
    ) AS valor_total_estimado,

    ROUND(
        SUM(valor_total_homologado), 2
    ) AS valor_total_homologado,

    COUNTIF(
        valor_total_homologado IS NULL
    ) AS contratos_sem_homologacao,

    COUNTIF(
        situacao_compra = 'Suspensa'
    ) AS contratos_suspensos

FROM
    `radar-compras-publicas.silver.contratacoes`;