CREATE DATABASE IF NOT EXISTS bank_darah
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bank_darah;

CREATE TABLE IF NOT EXISTS pengguna (
    id_pengguna INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nama VARCHAR(100) NOT NULL,
    role ENUM('PENDONOR','PETUGAS_MEDIS','ADMIN_PMI') NOT NULL,
    wajib_ganti_password TINYINT(1) NOT NULL DEFAULT 0,
    status_aktif TINYINT(1) NOT NULL DEFAULT 1,
    dibuat_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pendonor (
    id_pendonor INT AUTO_INCREMENT PRIMARY KEY,
    id_pengguna INT NULL UNIQUE,
    nik VARCHAR(20) NOT NULL UNIQUE,
    nama VARCHAR(100) NOT NULL,
    tanggal_lahir DATE NOT NULL,
    jenis_kelamin ENUM('L','P') NOT NULL,
    gol_darah ENUM('A','B','AB','O') NOT NULL,
    rhesus ENUM('+','-') NOT NULL,
    alamat VARCHAR(255),
    no_telepon VARCHAR(20),
    FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna)
      ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS petugas (
    id_petugas INT AUTO_INCREMENT PRIMARY KEY,
    id_pengguna INT NULL UNIQUE,
    nama VARCHAR(100) NOT NULL,
    jabatan VARCHAR(80) NOT NULL,
    FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna)
      ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS donor (
    id_donor INT AUTO_INCREMENT PRIMARY KEY,
    id_pendonor INT NOT NULL,
    id_petugas INT NOT NULL,
    tanggal_donor DATE NOT NULL,
    berat_badan DECIMAL(5,2) NOT NULL,
    hb DECIMAL(4,1) NOT NULL,
    tekanan_darah VARCHAR(20) NOT NULL,
    status_verifikasi ENUM('MENUNGGU','DITERIMA','DITOLAK') NOT NULL DEFAULT 'MENUNGGU',
    catatan VARCHAR(255),
    FOREIGN KEY (id_pendonor) REFERENCES pendonor(id_pendonor),
    FOREIGN KEY (id_petugas) REFERENCES petugas(id_petugas)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS kantong_darah (
    kode_kantong VARCHAR(30) PRIMARY KEY,
    id_donor INT NOT NULL,
    gol_darah ENUM('A','B','AB','O') NOT NULL,
    rhesus ENUM('+','-') NOT NULL,
    tanggal_ambil DATE NOT NULL,
    tanggal_kadaluarsa DATE NOT NULL,
    status ENUM('TERSEDIA','DIPESAN','TERPAKAI','KADALUARSA','KARANTINA') NOT NULL DEFAULT 'TERSEDIA',
    FOREIGN KEY (id_donor) REFERENCES donor(id_donor),
    INDEX idx_stok (gol_darah, rhesus, status, tanggal_kadaluarsa)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS permintaan_darah (
    id_permintaan INT AUTO_INCREMENT PRIMARY KEY,
    nama_rumah_sakit VARCHAR(150) NOT NULL,
    kontak VARCHAR(50),
    gol_darah ENUM('A','B','AB','O') NOT NULL,
    rhesus ENUM('+','-') NOT NULL,
    jumlah_kantong INT NOT NULL,
    tanggal_permintaan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status ENUM('MENUNGGU','DIPROSES','TERPENUHI','DITOLAK','TIDAK_TERPENUHI') NOT NULL DEFAULT 'MENUNGGU',
    catatan VARCHAR(255),
    CHECK (jumlah_kantong > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS transaksi_darah (
    id_transaksi INT AUTO_INCREMENT PRIMARY KEY,
    id_petugas INT NOT NULL,
    id_permintaan INT NULL,
    jenis ENUM('MASUK','KELUAR') NOT NULL,
    tanggal_transaksi DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    keterangan VARCHAR(255),
    FOREIGN KEY (id_petugas) REFERENCES petugas(id_petugas),
    FOREIGN KEY (id_permintaan) REFERENCES permintaan_darah(id_permintaan)
      ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS detail_transaksi (
    id_detail INT AUTO_INCREMENT PRIMARY KEY,
    id_transaksi INT NOT NULL,
    kode_kantong VARCHAR(30) NOT NULL,
    FOREIGN KEY (id_transaksi) REFERENCES transaksi_darah(id_transaksi)
      ON DELETE CASCADE,
    FOREIGN KEY (kode_kantong) REFERENCES kantong_darah(kode_kantong),
    UNIQUE KEY uq_kantong_transaksi (kode_kantong)
) ENGINE=InnoDB;


-- Akun awal Admin PMI. Password awal: Admin@12345
-- Password wajib diganti pada login pertama.
INSERT INTO pengguna
(username,password_hash,nama,role,wajib_ganti_password,status_aktif)
VALUES
('admin_pmi','pbkdf2_sha256$310000$BankDarahAdmin2026$EIgOuJysWA4v71IXDQUFR_af538FHseEOxxFKhICEDo','Administrator PMI','ADMIN_PMI',1,1)
ON DUPLICATE KEY UPDATE username=username;

-- Admin PMI juga dicatat sebagai petugas agar dapat tercatat pada transaksi.
INSERT INTO petugas (id_pengguna,nama,jabatan)
SELECT id_pengguna,'Administrator PMI','ADMINISTRATOR'
FROM pengguna
WHERE username='admin_pmi'
AND NOT EXISTS (
    SELECT 1 FROM petugas WHERE id_pengguna =
        (SELECT id_pengguna FROM pengguna WHERE username='admin_pmi')
);
