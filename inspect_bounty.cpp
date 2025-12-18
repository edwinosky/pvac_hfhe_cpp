#include <iostream>
#include <fstream>
#include <vector>
#include <iomanip>
#include "pvac/pvac.hpp"

using namespace pvac;
using namespace std;

// --- UTILS DE LECTURA STRICTA (REUTILIZADOS) ---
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
    Layer getLayer(istream& i) {
        Layer L{};
        L.rule = (RRule)i.get();
        if (L.rule == RRule::BASE) {
            L.seed.ztag = io::get64(i);
            L.seed.nonce.lo = io::get64(i);
            L.seed.nonce.hi = io::get64(i);
        } else if (L.rule == RRule::PROD) {
            L.pa = io::get32(i); L.pb = io::get32(i);
        } else { io::get64(i); io::get64(i); io::get64(i); }
        return L;
    }
    Edge getEdge(istream& i) {
        Edge e{};
        e.layer_id = io::get32(i);
        i.read((char*)&e.idx, 2);
        e.ch = (uint8_t)i.get();
        i.get(); e.w = io::getFp(i); e.s = io::getBv(i);
        return e;
    }
    Cipher getCipher(istream& i) {
        Cipher C;
        C.L.resize(io::get32(i)); C.E.resize(io::get32(i));
        for(auto& L : C.L) L = getLayer(i);
        for(auto& e : C.E) e = getEdge(i);
        return C;
    }
}

void inspect(const string& name, const string& path) {
    ifstream f(path, ios::binary);
    if (!f) { cout << "Error abriendo " << path << endl; return; }
    
    // Header
    io::get32(f); io::get32(f); io::get64(f);
    
    Cipher C = ser::getCipher(f);
    
    cout << "\n=== INSPECCION: " << name << " ===" << endl;
    cout << "Total Layers: " << C.L.size() << endl;
    
    for (size_t i = 0; i < C.L.size(); i++) {
        const auto& L = C.L[i];
        cout << "  Layer " << i << ": Rule=" << (int)L.rule;
        if (L.rule == RRule::BASE) {
            cout << " | Seed.Nonce: " << hex << L.seed.nonce.lo << "_" << L.seed.nonce.hi << dec;
        }
        cout << endl;
    }
    
    cout << "Total Edges: " << C.E.size() << endl;
    
    // Contar aristas por capa
    vector<int> edges_per_layer(C.L.size(), 0);
    for(const auto& e : C.E) {
        if(e.layer_id < edges_per_layer.size()) 
            edges_per_layer[e.layer_id]++;
    }
    
    for(size_t i=0; i<edges_per_layer.size(); i++) {
        cout << "  Edges pointing to Layer " << i << ": " << edges_per_layer[i] << endl;
    }
}

int main() {
    inspect("FILE A", "bounty2_data/a.ct");
    inspect("FILE B", "bounty2_data/b.ct");
    return 0;
}
