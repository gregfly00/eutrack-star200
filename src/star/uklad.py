"""Wspólny układ odniesienia części modelu.

Początek układu jak w etapie 0: na jezdni, w połowie rozstawu osi.
Blender: X w prawo (patrząc w kierunku jazdy), Y do przodu, Z do góry; metry.

Wymiary wzdłużne w `szacunki_ze_zdjecia` są liczone od osi przedniej
(ujemne = przed osią), więc `y_od_osi_przedniej` przelicza je na Y modelu.
"""


class Uklad:
    def __init__(self, p):
        self.p = p
        self.rozstaw_osi = p.m("rozstaw_osi")
        self.y_os_p = self.rozstaw_osi / 2
        self.y_os_t = -self.rozstaw_osi / 2
        # Promień koła bez ugięcia opony = wysokość osi nad jezdnią.
        self.promien_kola = p.m("srednica_zewnetrzna_opony_mm") / 2

    def y_od_osi_przedniej(self, nazwa):
        """Y modelu dla parametru wzdłużnego mierzonego od osi przedniej (mm, + do tyłu)."""
        return self.y_os_p - self.p.m(nazwa)

    def y_lista_od_osi_przedniej(self, nazwa):
        return [self.y_os_p - v for v in self.p.m_lista(nazwa)]


def oznacz(obj, material, czesc):
    """Zapisuje w obiekcie nazwę materiału (materialy.MATERIALY) i część SCS."""
    obj["star_material"] = material
    obj["star_czesc"] = czesc
    return obj
