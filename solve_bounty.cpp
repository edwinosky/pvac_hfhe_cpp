#include <iostream>
#include <fstream>
#include <vector>
#include <cstring>
#include <iomanip>
#include "pvac/pvac.hpp"

using namespace pvac;
using namespace std;

// --- UTILS DE LECTURA EXACTA ---

namespace io {
    // Lectura básica
    uint32_t get32(istream& i) { uint32_t x; i.read((char*)&x, 4); return x; }
    uint64_t get64(istream& i) { uint64_t x; i.read((char*)&x, 8); return x; }
    
    // Lectura de estructuras complejas
    BitVec getBv(istream& i) {
        int nbits = (int)get32(i);
        auto b = BitVec::make(nbits);
        size_t n_words = (nbits + 63) / 64;
        for (size_t j = 0; j < n_words; ++j) b.w[j] = get64(i);
        return b;
    }
    
    Fp getFp(istream& i) { return {get64(i), get64(i)}; } // lo, hi
}

namespace ser {
    // Deserialización de Cipher
    Layer getLayer(istream& i) {
        Layer L{};
        L.rule = (RRule)i.get();
        if (L.rule == RRule::BASE) {
            L.seed.ztag = io::get64(i);
            L.seed.nonce.lo = io::get64(i);
            L.seed.nonce.hi = io::get64(i);
        } else if (L.rule == RRule::PROD) {
            L.pa = io::get32(i);
            L.pb = io::get32(i);
        } else {
            io::get64(i); io::get64(i); io::get64(i); // Skip dummy
        }
        return L;
    }

    Edge getEdge(istream& i) {
        Edge e{};
        e.layer_id = io::get32(i);
        i.read((char*)&e.idx, 2);
        e.ch = (uint8_t)i.get();
        i.get(); // Padding obligatorio
        e.w = io::getFp(i);
        e.s = io::getBv(i);
        return e;
    }

    Cipher getCipher(istream& i) {
        Cipher C;
        uint32_t nL = io::get32(i);
        uint32_t nE = io::get32(i);
        C.L.resize(nL); 
        C.E.resize(nE);
        for (auto& L : C.L) L = getLayer(i);
        for (auto& e : C.E) e = getEdge(i);
        return C;
    }
}

// --- CARGADORES ---

// Carga estricta de PK (Sin atajos seekg)
PubKey loadPk_strict(const string& path) {
    ifstream i(path, ios::binary);
    if (!i) throw runtime_error("No se puede abrir PK: " + path);
    
    // Header
    if (io::get32(i) != 0x06660666) throw runtime_error("Bad PK Magic"); // Magic::PK
    if (io::get32(i) != 1) throw runtime_error("Bad PK Version");

    PubKey pk;
    // Params (Orden exacto de bounty2_test.cpp)
    pk.prm.m_bits = io::get32(i);
    pk.prm.B = io::get32(i);
    pk.prm.lpn_t = io::get32(i);
    pk.prm.lpn_n = io::get32(i);
    pk.prm.lpn_tau_num = io::get32(i);
    pk.prm.lpn_tau_den = io::get32(i);
    pk.prm.noise_entropy_bits = io::get32(i); // cast float a int en lectura cruda
    pk.prm.depth_slope_bits = io::get32(i);
    
    uint64_t t2 = io::get64(i);
    memcpy(&pk.prm.tuple2_fraction, &t2, 8);
    
    pk.prm.edge_budget = io::get32(i);
    
    // Core keys
    pk.canon_tag = io::get64(i);
    i.read((char*)pk.H_digest.data(), 32);
    
    // Vector H
    uint64_t size_H = io::get64(i);
    pk.H.resize(size_H);
    for(size_t k=0; k<size_H; k++) pk.H[k] = io::getBv(i);
    
    // Vector UBK Perm
    uint64_t size_perm = io::get64(i);
    pk.ubk.perm.resize(size_perm);
    for(size_t k=0; k<size_perm; k++) pk.ubk.perm[k] = (int)io::get32(i);
    
    // Vector UBK Inv
    uint64_t size_inv = io::get64(i);
    pk.ubk.inv.resize(size_inv);
    for(size_t k=0; k<size_inv; k++) pk.ubk.inv[k] = (int)io::get32(i);
    
    // Omega
    pk.omega_B = io::getFp(i);
    
    // PowG (LO QUE NECESITAMOS)
    uint64_t size_powg = io::get64(i);
    pk.powg_B.resize(size_powg);
    for(size_t k=0; k<size_powg; k++) pk.powg_B[k] = io::getFp(i);
    
    return pk;
}

vector<Cipher> loadCts_strict(const string& path) {
    ifstream i(path, ios::binary);
    if (!i) return {};
    if (io::get32(i) != 0x66699666) return {}; // Magic::CT
    io::get32(i); // Ver
    
    uint64_t count = io::get64(i);
    vector<Cipher> cts(count);
    for(auto& c : cts) c = ser::getCipher(i);
    return cts;
}

// --- SOLVER ---

void solve(const string& label, const string& path, const PubKey& pk) {
    auto cts = loadCts_strict(path);
    if(cts.empty()) { cout << label << ": Error cargando." << endl; return; }
    
    Fp total = fp_from_u64(0);
    int edge_count = 0;
    
    // Ataque de Suma Ponderada
    for(const auto& e : cts[0].E) {
        if(e.idx >= pk.powg_B.size()) continue;
        
        Fp G = pk.powg_B[e.idx];
        Fp term = fp_mul(e.w, G);
        
        if (e.ch == 0) total = fp_add(total, term); // SGN_P
        else total = fp_sub(total, term);           // SGN_M
        edge_count++;
    }
    
    // Resultado
    const uint64_t* res = reinterpret_cast<const uint64_t*>(&total);
    cout << "\n>>> RESULTADO " << label << " (" << edge_count << " edges):" << endl;
    cout << "    LO (uint64): " << res[0] << endl;
    cout << "    HI (uint64): " << res[1] << endl;
    cout << "    HEX: 0x" << hex << res[0] << dec << endl;

    if (res[1] != 0) {
        cout << "    [!] ALERTA: La parte alta (HI) no es cero." << endl;
        cout << "    Esto podria indicar un numero negativo en el campo o desbordamiento." << endl;
    }
}

int main() {
    try {
        cout << "Cargando PK (Modo Estricto)..." << endl;
        PubKey pk = loadPk_strict("bounty2_data/pk.bin");
        cout << "PK OK. Generadores: " << pk.powg_B.size() << endl;
        
        solve("FILE A", "bounty2_data/a.ct", pk);
        solve("FILE B", "bounty2_data/b.ct", pk);
        
    } catch (exception& e) {
        cerr << "FATAL: " << e.what() << endl;
        return 1;
    }
    return 0;
}
