"""Skrzynia ładunkowa jako bryły blokowe (GRE-186).

Wymiary wewnętrzne 4500 x 2200 mm i burty 500 mm z spec.yaml. Szerokość
zewnętrzna to szerokość pojazdu 2350 (spec.yaml: wymiary_mm.szerokosc; według
pomiaru przodu skrzynia wystaje ok. 100 mm poza kabinę), więc burty boczne
są grubsze od przedniej i tylnej. Tył skrzyni
leży na końcu zwisu tylnego (`zwis_tylny` liczony do końca skrzyni), więc
długość całkowita pojazdu wynika z danych, a przód skrzyni z długości
wewnętrznej i grubości burt (odstęp od kabiny jest wynikiem, nie wejściem).

Od dołu: podłużnice skrzyni na ramie (od górnej półki ramy do spodu
skrzyni), poprzeczki i obrzeże (od spodu skrzyni do spodu podłogi),
podłoga (górą na `wysokosc_podlogi_skrzyni`), burty stojące na podłodze.
"""
import geometria as g
from uklad import oznacz


def zbuduj(p, u):
    """Zwraca listę obiektów skrzyni (część SCS "chs")."""
    wynik = []
    dl = p.m("dlugosc_wewn_mm")
    sz = p.m("szerokosc_wewn_mm")
    h_burty = p.m("wysokosc_burt_mm")
    tb = p.m("grubosc_burty_mm")
    z_podloga = p.m("wysokosc_podlogi_skrzyni")
    z_spod = p.m("spod_skrzyni")
    z_podloga_dol = z_podloga - p.m("grubosc_podlogi_skrzyni_mm")
    z_rama = p.m("gora_ramy_mm")

    y_tyl = u.y_os_t - p.m("zwis_tylny")
    y_przod = y_tyl + dl + 2 * tb
    xw = sz / 2                          # wewnętrzna ściana burty bocznej
    xz = p.m("wymiary_mm.szerokosc") / 2  # zewnętrzna: skrzynia wyznacza szerokość pojazdu

    # podłoga i obrzeże
    wynik.append(oznacz(g.prostopadloscian("skrzynia_podloga", (-xw, y_tyl + tb, z_podloga_dol), (xw, y_przod - tb, z_podloga)),
                        "drewno", "chs"))
    obrzeze = [
        ((-xz, y_tyl, z_spod), (-xw, y_przod, z_podloga)),
        ((xw, y_tyl, z_spod), (xz, y_przod, z_podloga)),
        ((-xw, y_tyl, z_spod), (xw, y_tyl + tb, z_podloga)),
        ((-xw, y_przod - tb, z_spod), (xw, y_przod, z_podloga)),
    ]
    for i, (a, b) in enumerate(obrzeze):
        wynik.append(oznacz(g.prostopadloscian("skrzynia_obrzeze_%d" % i, a, b), "lakier_skrzyni", "chs"))

    # poprzeczki pod podłogą
    n = int(p.liczba("liczba_poprzeczek_skrzyni"))
    sp = p.m("szerokosc_polki_ramy_mm")
    for i in range(n):
        y = y_tyl + tb + sp / 2 + (dl - sp) * i / (n - 1)
        wynik.append(oznacz(g.prostopadloscian("skrzynia_poprzeczka_%d" % i, (-xw, y - sp / 2, z_spod), (xw, y + sp / 2, z_podloga_dol)),
                            "rama", "chs"))

    # podłużnice skrzyni nad podłużnicami ramy
    x_ramy = p.m("rozstaw_podluznic_mm") / 2 - sp / 2
    for sx, strona in ((-1, "l"), (1, "r")):
        x0, x1 = sorted((sx * (x_ramy - sp / 2), sx * (x_ramy + sp / 2)))
        wynik.append(oznacz(g.prostopadloscian("skrzynia_podluznica_" + strona, (x0, y_tyl + tb, z_rama), (x1, y_przod - tb, z_spod)),
                            "rama", "chs"))

    # burty
    z_burty = z_podloga + h_burty
    burty = {
        "burta_lewa": ((-xz, y_tyl, z_podloga), (-xw, y_przod, z_burty)),
        "burta_prawa": ((xw, y_tyl, z_podloga), (xz, y_przod, z_burty)),
        "burta_tylna": ((-xw, y_tyl, z_podloga), (xw, y_tyl + tb, z_burty)),
        "burta_przednia": ((-xw, y_przod - tb, z_podloga), (xw, y_przod, z_burty)),
    }
    for nazwa, (a, b) in burty.items():
        wynik.append(oznacz(g.prostopadloscian(nazwa, a, b), "lakier_skrzyni", "chs"))
    return wynik
