from dao.auth_dao import AuthDAO
from util.password_utils import verify_password, hash_password

class AuthService:
    def __init__(self):
        self.dao = AuthDAO()

    def login(self, username, password):
        user = self.dao.find_by_username(username.strip())
        if not user or not user["status_aktif"]:
            return None
        if not verify_password(password, user["password_hash"]):
            return None
        return user

    def change_password(self, user, new_password):
        self.dao.change_password(user["id_pengguna"], hash_password(new_password))

    def register_pendonor(self, data):
        password_hash = hash_password(data["password"])
        return self.dao.register_pendonor(
            data["username"], password_hash, data["nik"], data["nama"],
            data["tanggal_lahir"], data["jenis_kelamin"], data["gol_darah"],
            data["rhesus"], data["alamat"], data["no_telepon"])

    def create_petugas(self, username, password, nama, jabatan):
        return self.dao.create_petugas(username, hash_password(password), nama, jabatan)

    def reset_password(self, id_pengguna, password_baru):
        return self.dao.reset_password(id_pengguna, hash_password(password_baru))
