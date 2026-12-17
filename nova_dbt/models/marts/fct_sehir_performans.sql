with satislar as (
    select * from {{ ref('stg_satislar') }}
),

nufus as (
    select * from {{ ref('stg_nufus') }}
),

tatiller as (
    select distinct tatil_tarihi from {{ ref('stg_tatiller') }}
),

sehir_ozet as (
    select
        s.sehir,
        s.bolge,
        count(distinct s.siparis_id) as toplam_siparis_sayisi,
        count(distinct case when t.tatil_tarihi is not null then s.siparis_id end) as tatil_gunu_siparis_sayisi,
        count(distinct s.musteri_id) as tekil_musteri_sayisi,
        sum(s.miktar) as toplam_urun_adedi,
        round(sum(s.net_tutar), 2) as toplam_ciro,
        round(sum(s.net_kar), 2) as toplam_kar,
        round(avg(s.net_tutar), 2) as ortalama_sepet_tutari
    from satislar s
    left join tatiller t on s.siparis_tarihi = t.tatil_tarihi
    group by s.sehir, s.bolge
)

select
    s.sehir,
    s.bolge,
    n.nufus,
    n.enlem,
    n.boylam,
    s.toplam_siparis_sayisi,
    s.tatil_gunu_siparis_sayisi,
    round((s.tatil_gunu_siparis_sayisi * 100.0) / nullif(s.toplam_siparis_sayisi, 0), 2) as tatil_siparis_orani,
    s.tekil_musteri_sayisi,
    s.toplam_urun_adedi,
    s.toplam_ciro,
    s.toplam_kar,
    s.ortalama_sepet_tutari,
    -- 1000 kişi başına düşen ciro (Nüfus etkisini kıyaslamak için):
    round((s.toplam_ciro / n.nufus) * 1000, 2) as bin_kisi_basi_ciro
from sehir_ozet s
left join nufus n on s.sehir = n.sehir