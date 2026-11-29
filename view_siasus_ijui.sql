USE siasus_ijui;

CREATE OR REPLACE VIEW vw_siasus_ijui AS
SELECT
    p.pa_cmp AS mes_atendimento,
    p.pa_mvm AS mes_processamento,
    p.pa_coduni AS cnes,
    est.fantasia AS estabelecimento_fantasia,
    est.raz_soci AS estabelecimento_razao_social,
    est.natureza AS estabelecimento_natureza,
    p.pa_ufmun AS cod_mun_estabelecimento,
    mun_est.ds_nome AS nome_mun_estabelecimento,
    mic_est.ds_nome AS microrregiao_estabelecimento,
    p.pa_munpcn AS cod_mun_paciente,
    mun_pac.ds_nome AS nome_mun_paciente,
    mun_pac.co_uf AS uf_paciente,
    p.pa_proc_id AS cod_procedimento,
    proc.ip_dscr AS desc_procedimento,
    p.pa_tpfin AS tipo_financiamento,
    p.pa_subfin AS subtipo_financiamento,
    p.pa_nivcpl AS nivel_complexidade,
    p.pa_cbocod AS cod_cbo,
    prof.ds_cbo AS desc_cbo,
    p.pa_sexo AS sexo,
    p.pa_idade AS idade,
    p.pa_racacor AS raca_cor,
    p.pa_cidpri AS cod_cid,
    cid.cd_descr AS desc_cid,
    p.pa_qtdpro AS qtd_apresentada,
    p.pa_qtdapr AS qtd_aprovada,
    p.pa_valpro AS valor_apresentado,
    p.pa_valapr AS valor_aprovado
FROM pars p
LEFT JOIN (
    SELECT cnes, MAX(fantasia) AS fantasia, MAX(raz_soci) AS raz_soci, MAX(natureza) AS natureza
    FROM cadgerrs
    GROUP BY cnes
) est ON p.pa_coduni = est.cnes
LEFT JOIN (
    SELECT co_municip, MAX(ds_nome) AS ds_nome
    FROM tb_municip
    GROUP BY co_municip
) mun_est ON p.pa_ufmun = mun_est.co_municip
LEFT JOIN (
    SELECT co_municip, MAX(co_micibge) AS co_micibge
    FROM rl_municip_micibge
    GROUP BY co_municip
) rl ON mun_est.co_municip = rl.co_municip
LEFT JOIN (
    SELECT co_micibge, MAX(ds_nome) AS ds_nome
    FROM tb_micibge
    GROUP BY co_micibge
) mic_est ON rl.co_micibge = mic_est.co_micibge
LEFT JOIN (
    SELECT co_municip, MAX(ds_nome) AS ds_nome, MAX(co_uf) AS co_uf
    FROM tb_municip
    GROUP BY co_municip
) mun_pac ON p.pa_munpcn = mun_pac.co_municip
LEFT JOIN (
    SELECT ip_cod, MAX(ip_dscr) AS ip_dscr
    FROM tb_sigtaw
    GROUP BY ip_cod
) proc ON p.pa_proc_id = proc.ip_cod
LEFT JOIN (
    SELECT cbo, MAX(ds_cbo) AS ds_cbo
    FROM cbo
    GROUP BY cbo
) prof ON p.pa_cbocod = prof.cbo
LEFT JOIN (
    SELECT
        cd_cod,
        COALESCE(
            MAX(CASE WHEN cd_descr NOT LIKE '%IDENTIFICADO%' THEN cd_descr END),
            MAX(cd_descr)
        ) AS cd_descr
    FROM s_cid
    GROUP BY cd_cod
) cid ON p.pa_cidpri = cid.cd_cod
WHERE p.pa_ufmun = '431020';

SELECT COUNT(*) AS total_na_view
FROM vw_siasus_ijui;