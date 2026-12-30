# Boost and OpenSSL

Two large libraries come with ROSLIN's SDK besides the standard ones: Boost 1.89.0, the collection of C++ libraries from which much of the standard library grew, and OpenSSL 3.6.4, for encryption, digests and secure connections. Both are built for ROSLIN, static, over the SDK's own musl and libc++. This chapter describes what is provided, how a program uses it, and what to know on ROSLIN.

## Boost

All of Boost is in the SDK except Boost.Python, Boost.MPI and the parallel graph library. Its headers are in `/roslin/sdk/usr/include/boost`, which the compilers search with no `-I`, so `#include <boost/...>` works in `*C++`, `!Code` and a Makefile alike. Most of Boost consists of headers alone. The compiled parts are linked with `-lboost_<name>`:

| Library | Link with |
|---|---|
| atomic, charconv, chrono, container, context, contract, coroutine, date_time, exception, fiber, filesystem, graph, iostreams, json, locale, log and log_setup, nowide, process, program_options, random, regex, serialization and wserialization, thread, timer, type_erasure, url, wave | `-lboost_<name>`, as `-lboost_filesystem` |
| cobalt, cobalt_io | `-lboost_cobalt`, `-lboost_cobalt_io` |
| math | `-lboost_math_c99`, `-lboost_math_tr1` (and their `f` and `l` forms) |
| stacktrace | `-lboost_stacktrace_basic` or `-lboost_stacktrace_noop` |
| test | `-lboost_unit_test_framework`, `-lboost_test_exec_monitor`, `-lboost_prg_exec_monitor` |
| iostreams with compression | `-lboost_iostreams -lboost_zlib` |
| system | Headers only; `libboost_system.a` is empty, for Makefiles that still name it |

Boost's compiled libraries take about 37 MB and its headers 180 MB of the SDK. Its licence, the Boost Software License, and the notices of the parts it includes, are in `/roslin/sdk/usr/share/boost`.

### A program on Boost

The `cpp-boost-cli` template is a command built on Boost.Program_options and Boost.Filesystem:

```cpp
#include <boost/program_options.hpp>
#include <iostream>
#include <string>

namespace po = boost::program_options;

int main(int argc, char **argv)
{
    po::options_description opts("Options");
    opts.add_options()
        ("help,h", "show this help")
        ("tea,t", po::value<std::string>()->default_value("Black"), "the tea")
        ("minutes,m", po::value<int>()->default_value(4), "how long to brew it");
    po::variables_map vm;
    try {
        po::store(po::parse_command_line(argc, argv, opts), vm);
        po::notify(vm);
    } catch (const po::error &e) {
        std::cerr << e.what() << '\n' << opts;
        return 2;
    }
    if (vm.count("help")) { std::cout << opts; return 0; }
    std::cout << vm["tea"].as<std::string>() << " for " << vm["minutes"].as<int>() << " minutes\n";
}
```

```
*C++ brew.cpp -lboost_program_options
```

A CMake project finds Boost with `find_package(Boost CONFIG REQUIRED COMPONENTS program_options filesystem)` and links `Boost::program_options` (see [Make and CMake](../guide/04-make-and-cmake.md#cmake-and-ninja)).

### The parts most often wanted

| Library | For |
|---|---|
| Asio | Networking and timers, with callbacks or C++20 coroutines; the `cpp-service` template is built on it |
| Beast | HTTP and WebSocket, over Asio |
| JSON | Reading and writing JSON |
| Program_options | A command's options |
| Filesystem | Files and directories (much as `std::filesystem`) |
| Regex | Regular expressions, faster than `std::regex` |
| Algorithm, String_algo | More algorithms; splitting, trimming and joining strings |
| Container | `flat_map`, `small_vector`, `static_vector`, `stable_vector` |
| Date_Time | Dates and times |
| Graph | Graphs and their algorithms |
| Multiprecision | Integers and floating values of any size |
| Geometry | Points, polygons, distances and areas |
| Spirit | Parsers written in C++ |
| Test | A unit test framework |

### On ROSLIN

- **Locale** uses musl's `iconv`, not ICU, so it converts between character sets, but does not know languages' rules for case and sorting.
- **Stacktrace** gives addresses only, not function names, because a static program has no symboliser.
- **Interprocess**'s shared memory needs `/dev/shm`.
- **GIL** with clang 22 needs `-Wno-error=missing-template-arg-list-after-template-kw`.
- **Process** starts programs directly. The Unix tools, such as `ls`, are inside busybox's shell and are not programs that it can start.

## OpenSSL

OpenSSL's headers are in `/roslin/sdk/usr/include/openssl`, found with no `-I`, and its libraries are `libssl.a` and `libcrypto.a`. Link with `-lssl -lcrypto` (in that order), or `-lcrypto` alone for digests and ciphers without connections. Its licence, Apache 2.0, is in `/roslin/sdk/usr/share/openssl`.

This program computes a SHA-256 digest of a file:

```c
#include <openssl/evp.h>
#include <stdio.h>

int main(int argc, char **argv)
{
    FILE *f = fopen(argc > 1 ? argv[1] : "/roslin/sdk/README", "rb");
    if (!f) { perror("open"); return 1; }
    EVP_MD_CTX *ctx = EVP_MD_CTX_new();
    EVP_DigestInit_ex(ctx, EVP_sha256(), NULL);
    unsigned char buf[65536], md[EVP_MAX_MD_SIZE];
    size_t n;
    while ((n = fread(buf, 1, sizeof buf, f)) > 0) EVP_DigestUpdate(ctx, buf, n);
    unsigned int len = 0;
    EVP_DigestFinal_ex(ctx, md, &len);
    EVP_MD_CTX_free(ctx);
    fclose(f);
    for (unsigned i = 0; i < len; i++) printf("%02x", md[i]);
    printf("\n");
    return 0;
}
```

```
*CC sha.c -lcrypto
```

### Certificates

A program that makes TLS connections checks the server's certificate against a bundle of trusted ones. A ROSLIN machine has no `/etc/ssl`. Its bundle is `/roslin/Apps/!NetSurf/Resources/ca-bundle.txt`, which ROSLIN's own fetching uses. Load it explicitly:

```c
#include <openssl/ssl.h>

SSL_CTX *make_client_context(void)
{
    SSL_CTX *ctx = SSL_CTX_new(TLS_client_method());
    if (!ctx) return NULL;
    SSL_CTX_set_verify(ctx, SSL_VERIFY_PEER, NULL);
    if (SSL_CTX_load_verify_locations(ctx, "/roslin/Apps/!NetSurf/Resources/ca-bundle.txt", NULL) != 1) {
        SSL_CTX_free(ctx);
        return NULL;
    }
    return ctx;
}
```

or set the environment variable `SSL_CERT_FILE` to it. With Asio, `ssl::context::load_verify_file` takes the same path. Boost.Asio's `ssl::stream`, Beast's HTTPS and Boost.Redis's TLS all use the SDK's OpenSSL.

## See also

- [The C++ library](06-the-cpp-library.md)
- [Linux calls](05-linux-calls.md#sockets)
- [Make and CMake](../guide/04-make-and-cmake.md)
