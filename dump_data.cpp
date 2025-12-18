#include <iostream>
#include <fstream>
#include <vector>
#include <iomanip>
#include "pvac/pvac.hpp"

using namespace pvac;
using namespace std;

// Utiles de lectura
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
    // Saltamos layers para ir a edges
    void skipLayers(istream& i, int n) {
        for(int k=0; k<n; k++) {
            uint8_t r = i.get();
            if(r==0) { io::get64(i); io::get64(i); io::get64(i); }
            else { io::get32(i); io::get32(i); }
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

void dump(const string& name, const string& path) {
    ifstream f(path, ios::binary);
    io::get32(f); io::get32(f); io::get64(f);
    uint32_t nL = io::get32(f);
    uint32_t nE = io::get32(f);
    ser::skipLayers(f, nL);
    
    cout << "\n=== DUMP " << name << " (" << nE << " edges) ===" << endl;
    for(uint32_t i=0; i<nE; i++) {
        Edge e = ser::getEdge(f);
        // Imprimimos solo los primeros 10 y los ultimos para no saturar,
        // o todos si son pocos (son 40, imprimamos todos).
        const uint64_t* w_raw = reinterpret_cast<const uint64_t*>(&e.w);
        cout << "Edge " << i << ": Layer=" << e.layer_id 
             << " Idx=" << e.idx 
             << " Sign=" << (int)e.ch 
             << " W_lo=" << w_raw[0] 
             << " W_hi=" << w_raw[1] << endl;
    }
}

int main() {
    dump("FILE A", "bounty2_data/a.ct");
    dump("FILE B", "bounty2_data/b.ct");
    return 0;
}
