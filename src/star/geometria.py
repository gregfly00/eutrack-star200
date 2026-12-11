"""Proste bryły dla modelu blokowego (Blender bez interfejsu, bez dodatku SCS).

Wszystkie funkcje przyjmują wymiary w metrach i zwracają obiekt Blendera z
zastosowanymi przekształceniami (położenie zapisane w wierzchołkach, obiekt w
początku układu), z warstwą UV z rzutu pudełkowego. Żadnych liczb wymiarowych
tu nie ma: wymiary przychodzą z modułów części, a te biorą je z parametrów.

Układ jak w etapie 0: X w prawo (patrząc w kierunku jazdy), Y do przodu, Z do góry.
"""
import math

import bpy
import bmesh
from mathutils import Matrix, Vector

# Skala rzutu UV: ile metrów przypada na jedną długość tekstury. Tekstury są
# jednolite, więc liczba wpływa tylko na powtarzalność ewentualnego wzoru.
METRY_NA_TEKSTURE = 1.0
KAT_OSTRYCH_KRAWEDZI = math.radians(40.0)


def _uv_pudelkowe(bm):
    """Warstwa UV z rzutu na płaszczyznę prostopadłą do dominującej osi normalnej ściany."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        u_os, v_os = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[a]
        for petla in f.loops:
            co = petla.vert.co
            petla[uv].uv = (co[u_os] / METRY_NA_TEKSTURE, co[v_os] / METRY_NA_TEKSTURE)


def obiekt_z_bmesh(nazwa, bm, gladki=False):
    """Obiekt z gotowego bmesh (bm jest zwalniany)."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.normal_update()
    _uv_pudelkowe(bm)
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    if gladki:
        me.set_sharp_from_angle(angle=KAT_OSTRYCH_KRAWEDZI)
    obj = bpy.data.objects.new(nazwa, me)
    bpy.context.collection.objects.link(obj)
    return obj


def prostopadloscian(nazwa, od, do):
    """Prostopadłościan między narożnikami `od` i `do`."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    srodek = Vector([(a + b) / 2 for a, b in zip(od, do)])
    wymiar = [abs(b - a) for a, b in zip(od, do)]
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(srodek) @ Matrix.Diagonal(wymiar + [1.0]))
    return obiekt_z_bmesh(nazwa, bm)


def otoczka(nazwa, punkty, gladki=False):
    """Otoczka wypukła zbioru punktów (bryła wypukła opisana narożnikami)."""
    bm = bmesh.new()
    for p in punkty:
        bm.verts.new(p)
    wynik = bmesh.ops.convex_hull(bm, input=bm.verts, use_existing_faces=False)
    # convex_hull zostawia punkty leżące wewnątrz jako luźne wierzchołki
    luzne = {v for v in wynik.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert)}
    luzne |= {v for v in wynik.get("geom_unused", []) if isinstance(v, bmesh.types.BMVert)}
    luzne = [v for v in bm.verts if v in luzne]  # stała kolejność
    if luzne:
        bmesh.ops.delete(bm, geom=luzne, context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges)
    return obiekt_z_bmesh(nazwa, bm, gladki)


def _osie(os):
    """Indeksy (u, v, w) współrzędnych dla profilu w płaszczyźnie prostopadłej do osi `os`."""
    return {"x": (1, 2, 0), "y": (0, 2, 1), "z": (0, 1, 2)}[os]


def profil(nazwa, punkty_2d, os, od, do):
    """Wielokąt 2D wyciągnięty wzdłuż osi `os` od `od` do `do`.

    Profil w płaszczyźnie: dla os="x" (Y, Z), os="y" (X, Z), os="z" (X, Y).
    Wielokąt może być wklęsły (np. ceownik), byle prosty.
    """
    iu, iv, iw = _osie(os)
    bm = bmesh.new()

    def punkt(u, v, w):
        p = [0.0, 0.0, 0.0]
        p[iu], p[iv], p[iw] = u, v, w
        return p

    dol = [bm.verts.new(punkt(u, v, od)) for u, v in punkty_2d]
    gora = [bm.verts.new(punkt(u, v, do)) for u, v in punkty_2d]
    bm.faces.new(dol)
    bm.faces.new(list(reversed(gora)))
    n = len(punkty_2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([dol[i], dol[j], gora[j], gora[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obiekt_z_bmesh(nazwa, bm)


def obrot(nazwa, profil_xr, srodek=(0.0, 0.0, 0.0), boki=32, kat=360.0, kat_od=0.0, gladki=True):
    """Bryła obrotowa o osi X: zamknięty profil (x, r) obrócony wokół osi X.

    x - położenie wzdłuż osi koła, r - odległość od osi. Przy kącie < 360
    stopni powstaje wycinek (np. nadkole), kąt liczony od kierunku +Y w stronę +Z.
    """
    bm = bmesh.new()
    pelny = abs(kat - 360.0) < 1e-6
    kroki = boki if pelny else max(2, int(round(boki * kat / 360.0)))
    pierscienie = []
    for k in range(kroki if pelny else kroki + 1):
        a = math.radians(kat_od + kat * k / kroki)
        pierscienie.append([bm.verts.new((x + srodek[0], r * math.cos(a) + srodek[1], r * math.sin(a) + srodek[2]))
                            for x, r in profil_xr])
    n = len(profil_xr)
    pary = range(len(pierscienie)) if pelny else range(len(pierscienie) - 1)
    for k in pary:
        a, b = pierscienie[k], pierscienie[(k + 1) % len(pierscienie)]
        for i in range(n):
            j = (i + 1) % n
            sciana = [a[i], a[j], b[j], b[i]]
            # punkty na osi (r = 0) sklejają się w trójkąt
            if profil_xr[i][1] == 0.0 and profil_xr[j][1] == 0.0:
                continue
            if profil_xr[i][1] == 0.0:
                sciana = [a[i], a[j], b[j]]
            elif profil_xr[j][1] == 0.0:
                sciana = [a[i], a[j], b[i]]
            bm.faces.new(sciana)
    if not pelny:
        bm.faces.new(pierscienie[0])
        bm.faces.new(list(reversed(pierscienie[-1])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obiekt_z_bmesh(nazwa, bm, gladki)


def walec(nazwa, promien, dlugosc, srodek=(0.0, 0.0, 0.0), os="x", boki=24):
    """Walec o osi X, Y albo Z."""
    obj = obrot(nazwa, [(-dlugosc / 2, 0.0), (dlugosc / 2, 0.0), (dlugosc / 2, promien), (-dlugosc / 2, promien)],
                boki=boki)
    if os != "x":
        obr = {"y": Matrix.Rotation(math.pi / 2, 4, "Z"), "z": Matrix.Rotation(-math.pi / 2, 4, "Y")}[os]
        obj.data.transform(obr)
    obj.data.transform(Matrix.Translation(srodek))
    obj.data.update()
    return obj


def zastosuj_modyfikatory(obj):
    """Zapisuje wynik modyfikatorów w siatce obiektu (bez operatorów, więc bez okna)."""
    dg = bpy.context.evaluated_depsgraph_get()
    nowa = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    stara = obj.data
    obj.modifiers.clear()
    obj.data = nowa
    nowa.name = stara.name
    bpy.data.meshes.remove(stara)


def odejmij(obj, narzedzia):
    """Różnica brył (Boolean, solver EXACT); narzędzia są potem usuwane."""
    for i, n in enumerate(narzedzia):
        mod = obj.modifiers.new("odejmij_%d" % i, "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = n
        n.hide_render = True
    zastosuj_modyfikatory(obj)
    for n in narzedzia:
        usun(n)
    _popraw_uv(obj)


def powloka(obj, grubosc):
    """Pogrubienie powierzchni do środka bryły (ściany o grubości `grubosc`)."""
    mod = obj.modifiers.new("powloka", "SOLIDIFY")
    mod.thickness = grubosc
    mod.offset = -1.0
    mod.use_even_offset = True
    zastosuj_modyfikatory(obj)
    _popraw_uv(obj)


def _popraw_uv(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    _uv_pudelkowe(bm)
    bm.to_mesh(obj.data)
    bm.free()


def polacz(nazwa, obiekty, gladki=False):
    """Łączy obiekty w jeden (siatki są już w układzie świata)."""
    bm = bmesh.new()
    for o in obiekty:
        bm.from_mesh(o.data)
    for o in obiekty:
        usun(o)
    return obiekt_z_bmesh(nazwa, bm, gladki)


def usun(obj):
    """Usuwa obiekt razem z jego siatką."""
    me = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)


def lustro_x(obj, nazwa=None):
    """Kopia obiektu odbita względem płaszczyzny X = 0 (z poprawionymi normalnymi).

    Bez nazwy: obiekt jest zastępowany odbiciem i dostaje jego nazwę."""
    if nazwa is None:
        stara = obj.name
        nowy = lustro_x(obj, stara + "_lustro")
        usun(obj)
        nowy.name = stara
        nowy.data.name = stara
        return nowy
    me = obj.data.copy()
    me.name = nazwa
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.scale(bm, vec=(-1.0, 1.0, 1.0), verts=bm.verts)
    bmesh.ops.reverse_faces(bm, faces=bm.faces, flip_multires=False)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    nowy = bpy.data.objects.new(nazwa, me)
    bpy.context.collection.objects.link(nowy)
    return nowy


def przesun(obj, wektor):
    obj.data.transform(Matrix.Translation(wektor))
    obj.data.update()
    return obj


def obwiednia(obiekty):
    """(min, max) obwiedni obiektów w układzie świata."""
    mn = [math.inf] * 3
    mx = [-math.inf] * 3
    for o in obiekty:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], p[i])
                mx[i] = max(mx[i], p[i])
    return mn, mx
