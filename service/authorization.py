ROLE_ADMIN = "ADMIN_PMI"
ROLE_PETUGAS = "PETUGAS_MEDIS"
ROLE_PENDONOR = "PENDONOR"

MENU_BY_ROLE = {
    ROLE_ADMIN: {"1","2","3","4","5","6","7","8","9","10","11","12","0"},
    ROLE_PETUGAS: {"2","3","4","5","6","7","8","10","0"},
    ROLE_PENDONOR: {"1","2","0"},
}

def require_role(user, *roles):
    if user["role"] not in roles:
        raise PermissionError("Akses ditolak. Role akun tidak memiliki izin untuk fitur ini.")
