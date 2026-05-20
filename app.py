import os

from flask import Flask, render_template, request, jsonify, session
import numpy as np
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'cryptosim_dev_key_2024_change_in_production')

# ─────────────────────────────────────────────
#  UTILITY
# ─────────────────────────────────────────────
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def mod_inverse(a, m):
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None

# ─────────────────────────────────────────────
#  1. CAESAR CIPHER
# ─────────────────────────────────────────────
def caesar_process(text, shift, mode):
    steps = []
    result = []
    for i, char in enumerate(text):
        if char.isalpha():
            p_val = ord(char.upper()) - ord('A')
            if mode == 'encrypt':
                c_val = (p_val + shift) % 26
                sub_steps = [
                    f"① Konversi huruf ke angka : '{char.upper()}' = {p_val}  (posisi A=0, B=1, … Z=25)",
                    f"② Terapkan rumus enkripsi : ({p_val} + {shift}) mod 26",
                    f"③ Hitung                  : {p_val + shift} mod 26 = {c_val}",
                    f"④ Konversi angka ke huruf : {c_val} → '{chr(c_val + ord('A'))}'",
                ]
                out_char = chr(c_val + ord('A'))
                val_out = c_val
            else:
                c_val = p_val
                p_out = (c_val - shift + 26) % 26
                sub_steps = [
                    f"① Konversi huruf ke angka : '{char.upper()}' = {c_val}  (ini adalah C)",
                    f"② Terapkan rumus dekripsi : ({c_val} - {shift} + 26) mod 26",
                    f"③ Hitung                  : {c_val - shift + 26} mod 26 = {p_out}",
                    f"④ Konversi angka ke huruf : {p_out} → '{chr(p_out + ord('A'))}'",
                ]
                out_char = chr(p_out + ord('A'))
                val_out = p_out
            result.append(out_char)
            steps.append({
                'no': i + 1, 'char_in': char.upper(),
                'val_in': p_val, 'shift': shift,
                'val_out': val_out, 'char_out': out_char,
                'sub_steps': sub_steps, 'is_alpha': True
            })
        else:
            result.append(char)
            steps.append({
                'no': i + 1, 'char_in': char,
                'val_in': '—', 'shift': '—', 'val_out': '—', 'char_out': char,
                'sub_steps': ["Bukan huruf alfabet → dilewati, tidak diubah"],
                'is_alpha': False
            })
    return ''.join(result), steps

# ─────────────────────────────────────────────
#  2. VIGENERE CIPHER
# ─────────────────────────────────────────────
def vigenere_process(text, key, mode):
    key_upper = key.upper()
    steps = []
    result = []
    ki = 0
    for i, char in enumerate(text):
        if char.isalpha():
            p = ord(char.upper()) - ord('A')
            key_char = key_upper[ki % len(key_upper)]
            k = ord(key_char) - ord('A')
            if mode == 'encrypt':
                c = (p + k) % 26
                sub_steps = [
                    f"① Plaintext  '{char.upper()}' = {p}",
                    f"② Kunci ke-{ki+1}  '{key_char}' = {k}  (posisi dalam alfabet)",
                    f"③ Rumus enkripsi : ({p} + {k}) mod 26",
                    f"④ Hitung         : {p+k} mod 26 = {c}  → '{chr(c+ord('A'))}'",
                ]
                out_char = chr(c + ord('A'))
                val_out = c
            else:
                c_in = p
                p_out = (c_in - k + 26) % 26
                sub_steps = [
                    f"① Ciphertext '{char.upper()}' = {c_in}",
                    f"② Kunci ke-{ki+1}  '{key_char}' = {k}",
                    f"③ Rumus dekripsi : ({c_in} - {k} + 26) mod 26",
                    f"④ Hitung         : {c_in - k + 26} mod 26 = {p_out}  → '{chr(p_out+ord('A'))}'",
                ]
                out_char = chr(p_out + ord('A'))
                val_out = p_out
            result.append(out_char)
            steps.append({
                'no': i + 1, 'char_in': char.upper(),
                'val_in': p, 'key_char': key_char, 'key_val': k,
                'val_out': val_out, 'char_out': out_char,
                'sub_steps': sub_steps, 'is_alpha': True
            })
            ki += 1
        else:
            result.append(char)
            steps.append({
                'no': i + 1, 'char_in': char,
                'val_in': '—', 'key_char': '—', 'key_val': '—', 'val_out': '—',
                'char_out': char, 'sub_steps': ["Bukan huruf → dilewati"], 'is_alpha': False
            })
    return ''.join(result), steps

# ─────────────────────────────────────────────
#  3. AFFINE CIPHER
# ─────────────────────────────────────────────
def affine_process(text, a, b, mode):
    if gcd(a, 26) != 1:
        raise ValueError(f"'a' = {a} tidak valid — harus koprima dengan 26.")
    a_inv = mod_inverse(a, 26)
    steps = []
    result = []
    for i, char in enumerate(text):
        if char.isalpha():
            x = ord(char.upper()) - ord('A')
            if mode == 'encrypt':
                raw = a * x + b
                c = raw % 26
                sub_steps = [
                    f"① Konversi huruf ke angka : '{char.upper()}' = {x}  (ini adalah P)",
                    f"② Kalikan a × P           : {a} × {x} = {a*x}",
                    f"③ Tambahkan b             : {a*x} + {b} = {raw}",
                    f"④ Modulo 26               : {raw} mod 26 = {c}",
                    f"⑤ Konversi ke huruf       : {c} → '{chr(c+ord('A'))}'",
                ]
                out_char = chr(c + ord('A'))
                val_out = c
            else:
                c_in = x
                diff = (c_in - b) % 26
                p_out = (a_inv * diff) % 26
                sub_steps = [
                    f"① Konversi huruf ke angka : '{char.upper()}' = {c_in}  (ini adalah C)",
                    f"② Hitung (C − b) mod 26   : ({c_in} − {b}) mod 26 = {diff}",
                    f"③ Invers a⁻¹ = {a_inv}    : karena {a} × {a_inv} mod 26 = 1",
                    f"④ Kalikan a⁻¹ × (C−b)    : {a_inv} × {diff} = {a_inv*diff}",
                    f"⑤ Modulo 26               : {a_inv*diff} mod 26 = {p_out}",
                    f"⑥ Konversi ke huruf       : {p_out} → '{chr(p_out+ord('A'))}'",
                ]
                out_char = chr(p_out + ord('A'))
                val_out = p_out
            result.append(out_char)
            steps.append({
                'no': i + 1, 'char_in': char.upper(), 'val_in': x,
                'a': a, 'b': b, 'a_inv': a_inv,
                'val_out': val_out, 'char_out': out_char,
                'sub_steps': sub_steps, 'is_alpha': True
            })
        else:
            result.append(char)
            steps.append({
                'no': i + 1, 'char_in': char,
                'val_in': '—', 'a': '—', 'b': '—', 'a_inv': '—', 'val_out': '—',
                'char_out': char, 'sub_steps': ["Bukan huruf → dilewati"], 'is_alpha': False
            })
    return ''.join(result), steps

# ─────────────────────────────────────────────
#  4. HILL CIPHER
# ─────────────────────────────────────────────
def matrix_mod_inverse(matrix_list, mod):
    n = len(matrix_list)
    M = np.array(matrix_list, dtype=float)
    det = int(round(np.linalg.det(M))) % mod
    det = ((det % mod) + mod) % mod
    det_inv = mod_inverse(det, mod)
    if det_inv is None:
        raise ValueError(f"det(K) = {det} mod 26 tidak punya invers modular → pilih matriks lain.")
    M_int = np.array(matrix_list, dtype=int)
    adj = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(n):
            minor = np.delete(np.delete(M_int, i, axis=0), j, axis=1)
            adj[j, i] = int(round(np.linalg.det(minor.astype(float)))) * ((-1) ** (i + j))
    inv = (det_inv * adj) % mod
    return ((inv % mod) + mod) % mod

def parse_matrix(raw, n):
    vals = [int(x) for x in raw.replace('\n', ' ').split() if x.strip()]
    if len(vals) != n * n:
        raise ValueError(f"Matriks {n}×{n} butuh {n*n} angka, diberikan {len(vals)}.")
    return np.array(vals, dtype=int).reshape(n, n)

def hill_process(text, key_raw, n, mode):
    K = parse_matrix(key_raw, n)
    det = int(round(np.linalg.det(K.astype(float)))) % 26
    det_mod = ((det % 26) + 26) % 26
    if gcd(det_mod, 26) != 1:
        raise ValueError(f"det(K) = {det_mod} mod 26 tidak koprima dengan 26. Pilih matriks lain.")

    clean = ''.join(c for c in text.upper() if c.isalpha())
    while len(clean) % n != 0:
        clean += 'X'

    if mode == 'decrypt':
        K_inv = matrix_mod_inverse(K.tolist(), 26).astype(int)
        K_use = K_inv
        K_inv_display = K_inv.tolist()
    else:
        K_use = K
        K_inv_display = None

    blocks = []
    result_chars = []
    for bi in range(0, len(clean), n):
        block = clean[bi:bi+n]
        P = np.array([ord(c) - ord('A') for c in block], dtype=int)
        raw_vec = K_use @ P
        C = raw_vec % 26

        out_chars = ''.join(chr(int(v) + ord('A')) for v in C)
        result_chars.append(out_chars)

        mult_rows = []
        for row_i in range(n):
            terms = []
            total = 0
            for col_j in range(n):
                k_val = int(K_use[row_i, col_j])
                p_val = int(P[col_j])
                product = k_val * p_val
                total += product
                terms.append({'k': k_val, 'p': p_val, 'letter': block[col_j], 'product': product})
            final_val = int(C[row_i])
            mult_rows.append({
                'terms': terms,
                'raw_sum': int(raw_vec[row_i]),
                'final': final_val,
                'out_char': chr(final_val + ord('A'))
            })

        blocks.append({
            'block_no': bi // n + 1,
            'block_text': block,
            'P_vec': P.tolist(),
            'C_vec': C.tolist(),
            'out_text': out_chars,
            'mult_rows': mult_rows
        })

    return ''.join(result_chars), blocks, K.tolist(), K_inv_display, clean

# ─────────────────────────────────────────────
#  5. PLAYFAIR CIPHER
# ─────────────────────────────────────────────
def build_playfair_matrix(key):
    key = key.upper().replace('J', 'I')
    seen = []
    for ch in key:
        if ch.isalpha() and ch not in seen:
            seen.append(ch)
    for ch in 'ABCDEFGHIKLMNOPQRSTUVWXYZ':
        if ch not in seen:
            seen.append(ch)
    return [seen[r*5:(r+1)*5] for r in range(5)]

def find_pos(matrix, ch):
    for r, row in enumerate(matrix):
        if ch in row:
            return r, row.index(ch)
    raise ValueError(f"'{ch}' tidak ditemukan dalam matriks.")

def prepare_pairs(text):
    clean = ''.join(c for c in text.upper().replace('J', 'I') if c.isalpha())
    pairs = []
    i = 0
    while i < len(clean):
        a = clean[i]
        if i + 1 >= len(clean):
            pairs.append((a, 'X', f"'{a}' adalah huruf terakhir (ganjil) → ditambahkan 'X'"))
            i += 1
        elif clean[i] == clean[i+1]:
            pairs.append((a, 'X', f"'{a}' & '{clean[i+1]}' sama dalam satu pasang → sisipkan 'X'"))
            i += 1
        else:
            pairs.append((a, clean[i+1], f"Pasangkan '{a}' + '{clean[i+1]}'"))
            i += 2
    return pairs

def playfair_process(text, key, mode):
    matrix = build_playfair_matrix(key)
    if mode == 'encrypt':
        pairs = prepare_pairs(text)
    else:
        clean = ''.join(c for c in text.upper().replace('J', 'I') if c.isalpha())
        if len(clean) % 2 != 0:
            raise ValueError("Teks cipher harus genap untuk dekripsi Playfair.")
        pairs = [(clean[i], clean[i+1], f"Pasangkan '{clean[i]}' + '{clean[i+1]}'") for i in range(0, len(clean), 2)]

    steps = []
    result = []
    for idx, (a, b, pair_note) in enumerate(pairs):
        ra, ca = find_pos(matrix, a)
        rb, cb = find_pos(matrix, b)
        if ra == rb:
            if mode == 'encrypt':
                oa = matrix[ra][(ca + 1) % 5]
                ob = matrix[rb][(cb + 1) % 5]
                rule_id, rule = 1, "Baris Sama → Geser Kanan"
                detail_steps = [
                    f"① '{a}' di baris={ra}, kolom={ca}   |   '{b}' di baris={rb}, kolom={cb}",
                    f"② Kedua huruf berada di baris yang SAMA ({ra} = {rb})",
                    f"③ Aturan: enkripsi → geser ke kanan +1 (mod 5)",
                    f"④ '{a}': kolom {ca} → ({ca}+1) mod 5 = {(ca+1)%5} → '{oa}'",
                    f"⑤ '{b}': kolom {cb} → ({cb}+1) mod 5 = {(cb+1)%5} → '{ob}'",
                ]
            else:
                oa = matrix[ra][(ca - 1) % 5]
                ob = matrix[rb][(cb - 1) % 5]
                rule_id, rule = 1, "Baris Sama → Geser Kiri"
                detail_steps = [
                    f"① '{a}' di baris={ra}, kolom={ca}   |   '{b}' di baris={rb}, kolom={cb}",
                    f"② Kedua huruf berada di baris yang SAMA ({ra} = {rb})",
                    f"③ Aturan: dekripsi → geser ke kiri -1 (mod 5)",
                    f"④ '{a}': kolom {ca} → ({ca}-1) mod 5 = {(ca-1)%5} → '{oa}'",
                    f"⑤ '{b}': kolom {cb} → ({cb}-1) mod 5 = {(cb-1)%5} → '{ob}'",
                ]
        elif ca == cb:
            if mode == 'encrypt':
                oa = matrix[(ra + 1) % 5][ca]
                ob = matrix[(rb + 1) % 5][cb]
                rule_id, rule = 2, "Kolom Sama → Geser Bawah"
                detail_steps = [
                    f"① '{a}' di baris={ra}, kolom={ca}   |   '{b}' di baris={rb}, kolom={cb}",
                    f"② Kedua huruf berada di kolom yang SAMA ({ca} = {cb})",
                    f"③ Aturan: enkripsi → geser ke bawah +1 (mod 5)",
                    f"④ '{a}': baris {ra} → ({ra}+1) mod 5 = {(ra+1)%5} → '{oa}'",
                    f"⑤ '{b}': baris {rb} → ({rb}+1) mod 5 = {(rb+1)%5} → '{ob}'",
                ]
            else:
                oa = matrix[(ra - 1) % 5][ca]
                ob = matrix[(rb - 1) % 5][cb]
                rule_id, rule = 2, "Kolom Sama → Geser Atas"
                detail_steps = [
                    f"① '{a}' di baris={ra}, kolom={ca}   |   '{b}' di baris={rb}, kolom={cb}",
                    f"② Kedua huruf berada di kolom yang SAMA ({ca} = {cb})",
                    f"③ Aturan: dekripsi → geser ke atas -1 (mod 5)",
                    f"④ '{a}': baris {ra} → ({ra}-1) mod 5 = {(ra-1)%5} → '{oa}'",
                    f"⑤ '{b}': baris {rb} → ({rb}-1) mod 5 = {(rb-1)%5} → '{ob}'",
                ]
        else:
            oa = matrix[ra][cb]
            ob = matrix[rb][ca]
            rule_id, rule = 3, "Rectangle → Tukar Kolom"
            detail_steps = [
                f"① '{a}' di baris={ra}, kolom={ca}   |   '{b}' di baris={rb}, kolom={cb}",
                f"② Baris BEDA ({ra} ≠ {rb}) dan kolom BEDA ({ca} ≠ {cb}) → Aturan RECTANGLE",
                f"③ Tukar kolom, pertahankan baris masing-masing:",
                f"④ '{a}' (baris={ra}, kol={ca}) → ambil (baris={ra}, kol={cb}) = '{oa}'",
                f"⑤ '{b}' (baris={rb}, kol={cb}) → ambil (baris={rb}, kol={ca}) = '{ob}'",
            ]

        out = oa + ob
        result.append(out)
        steps.append({
            'no': idx + 1, 'pair_note': pair_note,
            'a': a, 'b': b,
            'pos_a': [ra, ca], 'pos_b': [rb, cb],
            'rule_id': rule_id, 'rule': rule,
            'out_a': oa, 'out_b': ob, 'output': out,
            'detail_steps': detail_steps
        })

    return ''.join(result), steps, matrix

# ─────────────────────────────────────────────
#  ROUTES
# ─────────────────────────────────────────────
CIPHERS_META = [
    {
        'id': 'caesar', 'name': 'Caesar Cipher', 'icon': '🔢',
        'subtitle': 'Substitusi Monoalfabetik',
        'desc': 'Setiap huruf digeser sebanyak K posisi dalam alfabet. Cipher tertua yang digunakan Julius Caesar.',
        'formula_enc': 'C = (P + K) mod 26',
        'formula_dec': 'P = (C − K + 26) mod 26',
        'legend': [
            ('C', 'Posisi huruf ciphertext (A=0, B=1, … Z=25)'),
            ('P', 'Posisi huruf plaintext  (A=0, B=1, … Z=25)'),
            ('K', 'Nilai shift / kunci       (rentang: 1 s.d. 25)'),
            ('mod 26', 'Operasi sisa bagi 26 — memastikan hasil tetap dalam rentang 0–25'),
        ]
    },
    {
        'id': 'vigenere', 'name': 'Vigenère Cipher', 'icon': '📝',
        'subtitle': 'Substitusi Polialtabetik',
        'desc': 'Menggunakan kata kunci yang diulang. Setiap huruf digeser sesuai nilai huruf kunci yang bersesuaian.',
        'formula_enc': 'Cᵢ = (Pᵢ + Kᵢ) mod 26',
        'formula_dec': 'Pᵢ = (Cᵢ − Kᵢ + 26) mod 26',
        'legend': [
            ('Cᵢ', 'Huruf ciphertext ke-i'),
            ('Pᵢ', 'Huruf plaintext ke-i'),
            ('Kᵢ', 'Huruf kunci ke-i, diulang jika habis  (A=0 … Z=25)'),
            ('i',  'Indeks urutan huruf (hanya huruf alfabet yang dihitung)'),
            ('mod 26', 'Operasi sisa bagi 26'),
        ]
    },
    {
        'id': 'affine', 'name': 'Affine Cipher', 'icon': '➗',
        'subtitle': 'Transformasi Linier',
        'desc': 'Kombinasi substitusi dan transposisi. Menggunakan fungsi linear dengan dua kunci a dan b.',
        'formula_enc': 'C = (a × P + b) mod 26',
        'formula_dec': 'P = a⁻¹ × (C − b) mod 26',
        'legend': [
            ('C',   'Posisi huruf ciphertext (A=0 … Z=25)'),
            ('P',   'Posisi huruf plaintext  (A=0 … Z=25)'),
            ('a',   'Koefisien pengali — WAJIB koprima dengan 26, yaitu gcd(a, 26) = 1'),
            ('b',   'Nilai geser / offset  (rentang: 0 s.d. 25)'),
            ('a⁻¹', 'Invers modular dari a  terhadap mod 26 — yaitu nilai x dimana (a × x) mod 26 = 1'),
            ('mod 26', 'Operasi sisa bagi 26'),
        ]
    },
    {
        'id': 'hill', 'name': 'Hill Cipher', 'icon': '🔲',
        'subtitle': 'Matriks Aritmetik',
        'desc': 'Vektor plaintext dikalikan matriks kunci lalu di-mod 26. Mendukung matriks 2×2, 3×3, dan 6×6.',
        'formula_enc': '[C] = K × [P]  mod 26',
        'formula_dec': '[P] = K⁻¹ × [C]  mod 26',
        'legend': [
            ('[C]',  'Vektor kolom huruf ciphertext (n × 1) — ditulis [C] untuk mewakili vektor C'),
            ('[P]',  'Vektor kolom huruf plaintext  (n × 1) — ditulis [P] untuk mewakili vektor P, setiap blok n huruf'),
            ('K',     'Matriks kunci persegi n×n'),
            ('K⁻¹',  'Invers matriks K mod 26  — syarat: det(K) koprima dengan 26'),
            ('n',     'Ukuran blok = ukuran matriks (pilihan: 2, 3, atau 6)'),
            ('mod 26','Setiap elemen hasil perkalian di-mod 26'),
            ('Padding','Jika panjang teks bukan kelipatan n, ditambahkan huruf X di akhir'),
        ]
    },
    {
        'id': 'playfair', 'name': 'Playfair Cipher', 'icon': '🔠',
        'subtitle': 'Bigram Matriks 5×5',
        'desc': 'Enkripsi dua huruf (bigram) sekaligus menggunakan matriks 5×5 yang dibentuk dari kata kunci.',
        'formula_enc': '3 aturan berdasarkan posisi pasangan huruf dalam matriks',
        'formula_dec': 'Kebalikan dari 3 aturan enkripsi',
        'legend': [
            ('Aturan 1 — Baris Sama',   'Enkripsi: geser kanan +1 (mod 5)  |  Dekripsi: geser kiri -1 (mod 5)'),
            ('Aturan 2 — Kolom Sama',   'Enkripsi: geser bawah +1 (mod 5)  |  Dekripsi: geser atas -1 (mod 5)'),
            ('Aturan 3 — Rectangle',    'Setiap huruf mengambil kolom huruf pasangannya, baris tetap'),
            ('J → I',                   'Huruf J tidak ada di matriks — selalu diganti dengan I'),
            ('Padding X',               'Huruf kembar dalam satu bigram / huruf ganjil di akhir → sisipkan/tambahkan X'),
        ]
    },
]

@app.route('/')
def index():
    valid_a_list = [v for v in range(1, 26) if gcd(v, 26) == 1]
    return render_template('index.html', ciphers=CIPHERS_META, valid_a_list=valid_a_list)

@app.route('/api/caesar', methods=['POST'])
def api_caesar():
    try:
        d = request.json
        text, shift, mode = d.get('text',''), int(d.get('shift',3)), d.get('mode','encrypt')
        if not text: raise ValueError('Teks tidak boleh kosong.')
        if not 1 <= shift <= 25: raise ValueError('Shift harus antara 1 dan 25.')
        output, steps = caesar_process(text, shift, mode)
        _save_history('Caesar Cipher', text, output, mode, f'Shift K = {shift}')
        return jsonify({'output': output, 'steps': steps, 'mode': mode})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/vigenere', methods=['POST'])
def api_vigenere():
    try:
        d = request.json
        text, key, mode = d.get('text',''), d.get('key',''), d.get('mode','encrypt')
        if not text: raise ValueError('Teks tidak boleh kosong.')
        if not key or not key.isalpha(): raise ValueError('Kunci harus berupa huruf alfabet.')
        output, steps = vigenere_process(text, key, mode)
        _save_history('Vigenère Cipher', text, output, mode, f'Key = {key.upper()}')
        return jsonify({'output': output, 'steps': steps, 'mode': mode})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/affine', methods=['POST'])
def api_affine():
    try:
        d = request.json
        text, a, b, mode = d.get('text',''), int(d.get('a',5)), int(d.get('b',8)), d.get('mode','encrypt')
        if not text: raise ValueError('Teks tidak boleh kosong.')
        valid_a = [v for v in range(1,26) if gcd(v,26)==1]
        if a not in valid_a: raise ValueError(f"'a' = {a} tidak valid. Yang valid: {valid_a}")
        a_inv = mod_inverse(a, 26)
        output, steps = affine_process(text, a, b, mode)
        _save_history('Affine Cipher', text, output, mode, f'a={a}, b={b}, a⁻¹={a_inv}')
        return jsonify({'output': output, 'steps': steps, 'mode': mode, 'a_inv': a_inv})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/hill', methods=['POST'])
def api_hill():
    try:
        d = request.json
        text = d.get('text','')
        key_raw = d.get('key_matrix','')
        n = int(d.get('size', 2))
        mode = d.get('mode','encrypt')
        if not text: raise ValueError('Teks tidak boleh kosong.')
        if n not in [2,3,6]: raise ValueError('Ukuran matriks harus 2, 3, atau 6.')
        output, blocks, K, K_inv, padded = hill_process(text, key_raw, n, mode)
        _save_history('Hill Cipher', text, output, mode, f'Matriks {n}×{n}')
        return jsonify({'output': output, 'blocks': blocks, 'K': K, 'K_inv': K_inv,
                        'padded': padded, 'n': n, 'mode': mode})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/playfair', methods=['POST'])
def api_playfair():
    try:
        d = request.json
        text, key, mode = d.get('text',''), d.get('key',''), d.get('mode','encrypt')
        if not text: raise ValueError('Teks tidak boleh kosong.')
        if not key or not key.isalpha(): raise ValueError('Kunci harus berupa huruf alfabet.')
        output, steps, matrix = playfair_process(text, key, mode)
        _save_history('Playfair Cipher', text, output, mode, f'Key = {key.upper()}')
        return jsonify({'output': output, 'steps': steps, 'matrix': matrix, 'mode': mode})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/history')
def api_history():
    return jsonify(session.get('history', []))

@app.route('/api/history/clear', methods=['POST'])
def api_history_clear():
    session['history'] = []
    return jsonify({'status': 'cleared'})

def _save_history(cipher, text_in, text_out, mode, key_info):
    if 'history' not in session:
        session['history'] = []
    session['history'].insert(0, {
        'id': len(session['history']) + 1,
        'cipher': cipher, 'mode': mode,
        'input':  text_in[:60]  + ('…' if len(text_in)  > 60 else ''),
        'output': text_out[:60] + ('…' if len(text_out) > 60 else ''),
        'key_info': key_info,
        'ts': datetime.now().strftime('%H:%M:%S')
    })
    session['history'] = session['history'][:25]
    session.modified = True

if __name__ == '__main__':
    app.run(debug=True, port=5000)
