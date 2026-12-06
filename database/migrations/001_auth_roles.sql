USE bank_darah;

-- Jalankan satu kali pada database lama yang sudah berisi data.
-- Tambahkan kolom status akun dan kewajiban mengganti password.
ALTER TABLE pengguna
    ADD COLUMN IF NOT EXISTS wajib_ganti_password TINYINT(1) NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS status_aktif TINYINT(1) NOT NULL DEFAULT 1;

-- Perluas ENUM sementara agar role lama PETUGAS dapat dimigrasikan.
ALTER TABLE pengguna
    MODIFY role ENUM('PENDONOR','PETUGAS','PETUGAS_MEDIS','ADMIN_PMI') NOT NULL;

UPDATE pengguna SET role='PETUGAS_MEDIS' WHERE role='PETUGAS';

ALTER TABLE pengguna
    MODIFY role ENUM('PENDONOR','PETUGAS_MEDIS','ADMIN_PMI') NOT NULL;

-- Akun awal Admin PMI. Password awal: Admin@12345
-- Wajib diganti saat login pertama.
INSERT INTO pengguna
(username,password_hash,nama,role,wajib_ganti_password,status_aktif)
VALUES
('admin_pmi','pbkdf2_sha256$310000$BankDarahAdmin2026$EIgOuJysWA4v71IXDQUFR_af538FHseEOxxFKhICEDo','Administrator PMI','ADMIN_PMI',1,1)
ON DUPLICATE KEY UPDATE username=username;

-- Hubungkan Admin PMI ke tabel petugas agar transaksi tetap memiliki id_petugas.
INSERT INTO petugas (id_pengguna,nama,jabatan)
SELECT id_pengguna,'Administrator PMI','ADMINISTRATOR'
FROM pengguna
WHERE username='admin_pmi'
AND NOT EXISTS (
    SELECT 1 FROM petugas WHERE id_pengguna =
        (SELECT id_pengguna FROM pengguna WHERE username='admin_pmi')
);
