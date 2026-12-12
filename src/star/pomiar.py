"""Pomiar zbudowanego modelu i porównanie z danymi (kryterium GRE-184..186).

Mierzy geometrię (obwiednie obiektów i wierzchołki), a nie parametry, więc
wykrywa błędy składania: gdyby część stała w złym miejscu, pomiar się nie
zgodzi z danymi. Wartości oczekiwane czyta z danych przez ten sam czytnik.

    python -I pomiar.py [--dane katalog] [plik_wyniku.md]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import geometria as g  # noqa: E402
import parametry  # noqa: E402
import scena  # noqa: E402


def _ob(nazwa):
    return g.obwiednia([bpy.data.objects[nazwa]])


def _srodek(nazwa, i):
    mn, mx = _ob(nazwa)
    return (mn[i] + mx[i]) / 2


def zmierz(p, model, kola):
    """Lista wierszy (wielkość, oczekiwane mm, opis źródła, zmierzone mm)."""
    mm = 1000.0
    y_os_p = _srodek("wheel_f_1_0_f_tire", 1)
    y_os_t = _srodek("wheel_r_1_0_r_tire", 1)
    # bez detali zewnętrznych kabiny (lusterka, kierunkowskazy boczne...): wymiary nadwozia
    bryly = [o for o in model.obiekty if not o.get("star_detal")]
    mn_all, mx_all = g.obwiednia(bryly + kola)
    lusterka = [o for o in model.obiekty if o.name.startswith("lusterko_obudowa")]
    mn_lus, mx_lus = g.obwiednia(lusterka)
    kab = bpy.data.objects["kabina_powloka"]
    mn_k, mx_k = _ob("kabina_powloka")
    czolo = [kab.matrix_world @ v.co for v in kab.data.vertices if (kab.matrix_world @ v.co).y > mx_k[1] - 1e-4]
    plaski_przod = max(v.x for v in czolo) - min(v.x for v in czolo)
    mn_bt, mx_bt = _ob("burta_tylna")
    mn_bp, mx_bp = _ob("burta_przednia")
    mn_bl, mx_bl = _ob("burta_lewa")
    mn_br, mx_br = _ob("burta_prawa")
    mn_d, mx_d = _ob("drzwi_r")
    szcz = p.m("szczelina_drzwi_mm")
    mn_z, mx_z = _ob("zderzak")
    mn_zb, mx_zb = _ob("zbiornik_paliwa")
    mn_o, mx_o = _ob("wheel_f_1_0_f_tire")
    szyby = [o for o in model.obiekty if o.name.startswith("szyba_przednia")]
    mn_s, mx_s = g.obwiednia(szyby)
    od_osi = lambda y: (y_os_p - y) * mm  # noqa: E731  (mm za osią przednią, ujemne = przed)

    dl_calk = p.mm("zwis_przedni") + p.mm("rozstaw_osi") + p.mm("zwis_tylny")
    w = [
        ("rozstaw osi", p.mm("rozstaw_osi"), "spec: wymiary_mm.rozstaw_osi", (y_os_p - y_os_t) * mm),
        ("długość całkowita", dl_calk, "zwis_przedni + rozstaw_osi + zwis_tylny (spec dlugosc: 6470, inne 6430)",
         (mx_all[1] - mn_all[1]) * mm),
        ("zwis przedni (do przodu zderzaka)", p.mm("zwis_przedni"), "spec: wymiary_mm.zwis_przedni", (mx_all[1] - y_os_p) * mm),
        ("zwis tylny (do końca skrzyni)", p.mm("zwis_tylny"), "spec: wymiary_mm.zwis_tylny", (y_os_t - mn_all[1]) * mm),
        ("szerokość całkowita (bez lusterek)", p.mm("wymiary_mm.szerokosc"), "spec: wymiary_mm.szerokosc", (mx_all[0] - mn_all[0]) * mm),
        ("rozpiętość lusterek (informacyjnie)", 2480, "spec: wymiary_mm.szerokosc.inne 2480, 'być może z lusterkami' (niepewne)",
         (mx_lus[0] - mn_lus[0]) * mm),
        ("wysokość kabiny (dach)", p.mm("wysokosc_kabiny"), "spec: wymiary_mm.wysokosc_kabiny", mx_k[2] * mm),
        ("szerokość kabiny", p.mm("szerokosc_kabiny"), "spec: przod_kabiny_678.bryla", (mx_k[0] - mn_k[0]) * mm),
        ("płaska część przodu kabiny", p.mm("plaska_czesc_przodu_szerokosc"), "spec: przod_kabiny_678.bryla", plaski_przod * mm),
        ("długość kabiny (dół)", p.mm("dlugosc_kabiny"), "spec: szacunki_ze_zdjecia", (mx_k[1] - mn_k[1]) * mm),
        ("przednia ściana kabiny od osi", p.mm("przednia_sciana_kabiny"), "spec: szacunki_ze_zdjecia", od_osi(mx_k[1])),
        ("tylna ściana kabiny od osi", p.mm("tylna_sciana_kabiny"), "spec: szacunki_ze_zdjecia", od_osi(mn_k[1])),
        ("przednia krawędź drzwi od osi", p.mm("przednia_krawedz_drzwi"), "spec: szacunki_ze_zdjecia", od_osi(mx_d[1] + szcz)),
        ("tylna krawędź drzwi od osi", p.mm("tylna_krawedz_drzwi"), "spec: szacunki_ze_zdjecia", od_osi(mn_d[1] - szcz)),
        ("szyba czołowa dół", sorted(p.wartosc("wysokosci_h.szyba_czolowa"))[0], "spec: przod_kabiny_678", (mn_s[2] + 0.01) * mm),
        ("szyba czołowa góra", sorted(p.wartosc("wysokosci_h.szyba_czolowa"))[1], "spec: przod_kabiny_678", (mx_s[2] - 0.01) * mm),
        ("przód zderzaka od osi", p.mm("przod_zderzaka"), "spec: szacunki_ze_zdjecia", od_osi(mx_z[1])),
        ("zderzak dół", sorted(p.wartosc("wysokosci_h.zderzak"))[0], "spec: przod_kabiny_678", mn_z[2] * mm),
        ("zderzak góra", sorted(p.wartosc("wysokosci_h.zderzak"))[1], "spec: przod_kabiny_678 (z boku: 840)", mx_z[2] * mm),
        ("podłoga skrzyni (góra)", p.mm("wysokosc_podlogi_skrzyni"), "spec: wymiary_mm", _ob("skrzynia_podloga")[1][2] * mm),
        ("spód skrzyni", p.mm("spod_skrzyni"), "spec: szacunki_ze_zdjecia", g.obwiednia([o for o in model.obiekty if o.name.startswith("skrzynia_obrzeze")])[0][2] * mm),
        ("góra burt", p.mm("gora_burty"), "spec: szacunki_ze_zdjecia (500 nad podłogą: 1700)", mx_bl[2] * mm),
        ("długość skrzyni wewnętrzna", p.mm("dlugosc_wewn_mm"), "spec: skrzynia_ladunkowa", (mn_bp[1] - mx_bt[1]) * mm),
        ("szerokość skrzyni wewnętrzna", p.mm("szerokosc_wewn_mm"), "spec: skrzynia_ladunkowa", (mn_br[0] - mx_bl[0]) * mm),
        ("długość skrzyni zewnętrzna", p.mm("koniec_skrzyni") - p.mm("przod_skrzyni"), "spec: koniec_skrzyni - przod_skrzyni",
         (mx_bp[1] - mn_bt[1]) * mm),
        ("przód skrzyni od osi", p.mm("przod_skrzyni"), "spec: szacunki_ze_zdjecia", od_osi(mx_bp[1])),
        ("koniec skrzyni od osi", p.mm("koniec_skrzyni"), "spec: szacunki_ze_zdjecia", od_osi(mn_bt[1])),
        ("odstęp kabina - skrzynia", p.mm("odstep_kabina_skrzynia"), "spec: szacunki_ze_zdjecia", (mn_k[1] - mx_bp[1]) * mm),
        ("średnica opony", p.mm("srednica_zewnetrzna_opony_mm"), "spec: kola", (mx_o[2] - mn_o[2]) * mm),
        ("rozstaw kół przednich", p.mm("rozstaw_kol_przod"), "spec: wymiary_mm",
         (_srodek("wheel_f_1_0_f_tire", 0) - _srodek("wheel_f_0_0_f_tire", 0)) * mm),
        ("rozstaw kół tylnych (środki par)", p.mm("rozstaw_kol_tyl"), "spec: wymiary_mm",
         (_srodek("wheel_r_1_0_r_tire", 0) - _srodek("wheel_r_0_0_r_tire", 0)) * mm),
        ("zbiornik paliwa początek od osi", sorted(p.wartosc("wzdluz_mm.zbiornik_paliwa"))[0], "spec: szacunki_ze_zdjecia", od_osi(mx_zb[1])),
        ("zbiornik paliwa koniec od osi", sorted(p.wartosc("wzdluz_mm.zbiornik_paliwa"))[1], "spec: szacunki_ze_zdjecia", od_osi(mn_zb[1])),
        ("zbiornik paliwa dół", sorted(p.wartosc("wysokosci_mm.zbiornik_paliwa"))[0], "spec: szacunki_ze_zdjecia", mn_zb[2] * mm),
        ("zbiornik paliwa góra", sorted(p.wartosc("wysokosci_mm.zbiornik_paliwa"))[1], "spec: szacunki_ze_zdjecia", mx_zb[2] * mm),
        ("zbiornik po lewej stronie (x środka < 0)", -1, "GRE-186", -1 if mx_zb[0] < 0 else 1),
    ]
    return w


def tabela(wiersze, katalog):
    out = ["Pomiar modelu (dane: %s)" % katalog, "",
           "| wielkość | oczekiwane [mm] | zmierzone [mm] | różnica [mm] | skąd oczekiwane |",
           "|---|---:|---:|---:|---|"]
    for nazwa, ocz, zrodlo, zm in wiersze:
        out.append("| %s | %.0f | %.1f | %+.1f | %s |" % (nazwa, ocz, zm, zm - ocz, zrodlo))
    return "\n".join(out)


def zbuduj_i_zmierz(p):
    model = scena.zbuduj_ciezarowke(p)
    kola = scena.kola_na_lokatorach(p, model)
    return model, kola, zmierz(p, model, kola)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = parametry.Parametry(parametry.katalog_danych())
    _, _, wiersze = zbuduj_i_zmierz(p)
    tekst = tabela(wiersze, p.katalog)
    print(tekst)
    argumenty = parametry.bez_opcji()[1:]
    if argumenty:
        with open(argumenty[0], "w", encoding="utf-8") as f:
            f.write(tekst + "\n")
