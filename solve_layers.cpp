#include <iostream>
#include <fstream>
#include <vector>
#include <map>
#include <iomanip>
#include "pvac/pvac.hpp"

using namespace pvac;
using namespace std;

// --- LEER BYTES ---
namespace io {
    uint32_t get32(istream& i) { uint32_t x; i.read((char*)&x, 4); return x; }
    uint64_t get64(istream& i) { uint64_t x; i.read((char*)&x, 8); return x; }
    BitVec getBv(istream& i) {
        int n = (int)get32(i); auto b = BitVec::make(n);
        for(size_t j=0; j<(n+63)/64; ++j) b.w[j] = get64(i); return b;
    }
    Fp getFp(istream& i) { return {get64(i), get64(i)}; }
}

namespace ser {
    // Solo necesitamos los Edges, pero debemos leer Layers para avanzar el puntero
    void skipLayers(istream& i, int n) {
        for(int k=0; k<n; k++) {
            uint8_t r = i.get();
            if(r==0) { io::get64(i); io::get64(i); io::get64(i); }
            else { io::get32(i); io::get32(i); } // PROD
        }
    }
    
    Edge getEdge(istream& i) {
        Edge e{};
        e.layer_id = io::get32(i);
        i.read((char*)&e.idx, 2);
        e.ch = (uint8_t)i.get();
        i.get(); e.w = io::getFp(i); e.s = io::getBv(i);
        return e;
    }
}

// --- SOLVER ---
void solve_split(const string& label, const string& path, const vector<Fp>& gens) {
    ifstream f(path, ios::binary);
    if (!f) return;
    io::get32(f); io::get32(f); io::get64(f); // Header
    
    uint32_t nL = io::get32(f);
    uint32_t nE = io::get32(f);
    
    ser::skipLayers(f, nL);
    
    // Acumuladores separados por Capa
    map<int, Fp> sums;
    sums[0] = fp_from_u64(0);
    sums[1] = fp_from_u64(0);
    
    for(uint32_t i=0; i<nE; i++) {
        Edge e = ser::getEdge(f);
        if(e.idx >= gens.size()) continue;
        
        Fp term = fp_mul(e.w, gens[e.idx]);
        
        if (e.ch == 0) sums[e.layer_id] = fp_add(sums[e.layer_id], term);
        else           sums[e.layer_id] = fp_sub(sums[e.layer_id], term);
    }
    
    // Imprimir RAW values (Fp parts)
    cout << "\n--- " << label << " ---" << endl;
    
    // LAYER 0
    const uint64_t* r0 = reinterpret_cast<const uint64_t*>(&sums[0]);
    cout << "Layer 0 LO: " << r0[0] << endl;
    cout << "Layer 0 HI: " << r0[1] << endl;
    
    // LAYER 1
    const uint64_t* r1 = reinterpret_cast<const uint64_t*>(&sums[1]);
    cout << "Layer 1 LO: " << r1[0] << endl;
    cout << "Layer 1 HI: " << r1[1] << endl;
}

int main() {
    // Cargar Generadores
    ifstream f("bounty2_data/pk.bin", ios::binary);
    f.seekg(52 + 8 + 32, ios::cur);
    
    // Skip Vectors
    auto skip = [&](int t) {
        uint64_t s = io::get64(f);
        if(t==0) for(size_t k=0; k<s; k++) { 
            uint32_t b = io::get32(f); f.seekg(((b+63)/64)*8, ios::cur); 
        } else f.seekg(s*4, ios::cur);
    };
    skip(0); skip(1); skip(1); io::getFp(f);
    
    vector<Fp> gens(io::get64(f));
    for(auto& g : gens) g = io::getFp(f);
    
    solve_split("FILE A", "bounty2_data/a.ct", gens);
    solve_split("FILE B", "bounty2_data/b.ct", gens);
    
    return 0;
}
