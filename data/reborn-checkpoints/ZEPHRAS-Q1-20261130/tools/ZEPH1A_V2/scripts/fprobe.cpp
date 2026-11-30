// FPROBE: read-only batch reader for the local WoW Forever install and the local retail install.
//   fprobe <ForeverCasc.ini> <retail.ini> <ids.txt> <outdir>
// For every FileDataID in ids.txt it reads the original bytes from both installs and prints one line
//   <id> same|differ|new|retailonly|none <foreverSize> <retailSize>
// and writes the Forever bytes to <outdir>/<id>.bin when Forever has the file. Nothing is modified.
#include "Engine/Source/Retail/CascSource.h"
#include "Engine/Source/Retail/SourceContext.h"
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    if (argc != 5) { std::fprintf(stderr, "usage: fprobe forever.ini retail.ini ids.txt outdir\n"); return 2; }
    Retail::CascSource forever(Retail::SourceKind::Forever), retail(Retail::SourceKind::Retail);
    std::string error;
    {
        Retail::SourceScope scope(Retail::SourceKind::Forever);
        if (!forever.Configure(argv[1], error)) { std::fprintf(stderr, "forever: %s\n", error.c_str()); return 1; }
    }
    if (!retail.Configure(argv[2], error)) { std::fprintf(stderr, "retail: %s\n", error.c_str()); return 1; }
    std::ifstream list(argv[3]);
    for (std::string id; std::getline(list, id);) {
        while (!id.empty() && (id.back() == '\r' || id.back() == ' ')) id.pop_back();
        if (id.empty()) continue;
        std::vector<uint8_t> a, b;
        bool f = false, r = false;
        {
            Retail::SourceScope scope(Retail::SourceKind::Forever);
            f = forever.Inspect(("forever/" + id).c_str(), a, error);
        }
        {
            Retail::SourceScope scope(Retail::SourceKind::Retail);
            r = retail.Inspect(("retail/" + id).c_str(), b, error);
        }
        const char* state = f ? (r ? (a == b ? "same" : "differ") : "new") : (r ? "retailonly" : "none");
        if (f) {
            std::ofstream out(std::string(argv[4]) + "/" + id + ".bin", std::ios::binary);
            if (!out.write(reinterpret_cast<const char*>(a.data()), a.size())) { std::fprintf(stderr, "write failed %s\n", id.c_str()); return 1; }
        }
        std::printf("%s %s %zu %zu\n", id.c_str(), state, f ? a.size() : 0, r ? b.size() : 0);
        std::fflush(stdout);
    }
    return 0;
}
