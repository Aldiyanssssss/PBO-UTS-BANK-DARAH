from abc import ABC, abstractmethod

class Pengguna(ABC):
    def __init__(self, id_pengguna, username, nama):
        self.__id_pengguna = id_pengguna
        self.__username = username
        self.__nama = nama

    @property
    def id_pengguna(self):
        return self.__id_pengguna

    @property
    def username(self):
        return self.__username

    @property
    def nama(self):
        return self.__nama

    @abstractmethod
    def get_role(self):
        pass


class Pendonor(Pengguna):
    def __init__(self, id_pendonor, nik, nama, tanggal_lahir, jenis_kelamin,
                gol_darah, rhesus, alamat=None, no_telepon=None,
                id_pengguna=None, username=""):
        super().__init__(id_pengguna, username, nama)
        self.__id_pendonor = id_pendonor
        self.__nik = nik
        self.__tanggal_lahir = tanggal_lahir
        self.__jenis_kelamin = jenis_kelamin
        self.__gol_darah = gol_darah
        self.__rhesus = rhesus
        self.__alamat = alamat
        self.__no_telepon = no_telepon

    @property
    def id_pendonor(self): return self.__id_pendonor
    @property
    def nik(self): return self.__nik
    @property
    def tanggal_lahir(self): return self.__tanggal_lahir
    @property
    def jenis_kelamin(self): return self.__jenis_kelamin
    @property
    def gol_darah(self): return self.__gol_darah
    @property
    def rhesus(self): return self.__rhesus
    @property
    def alamat(self): return self.__alamat
    @property
    def no_telepon(self): return self.__no_telepon

    def get_role(self):
        return "PENDONOR"


class Petugas(Pengguna):
    def __init__(self, id_petugas, nama, jabatan, id_pengguna=None, username=""):
        super().__init__(id_pengguna, username, nama)
        self.__id_petugas = id_petugas
        self.__jabatan = jabatan

    @property
    def id_petugas(self): return self.__id_petugas
    @property
    def jabatan(self): return self.__jabatan

    def get_role(self):
        return "PETUGAS_MEDIS"


class AdminPMI(Pengguna):
    """Representasi administrator dengan hak akses tertinggi."""

    def get_role(self):
        return "ADMIN_PMI"
