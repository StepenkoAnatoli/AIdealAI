// Single-owner CPU engine. All calls for a handle run on the same worker.
#include "llama.h"
#include <jni.h>
#include <algorithm>
#include <cmath>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
struct Engine {
    llama_model *model = nullptr;
    llama_context *ctx = nullptr;
    llama_sampler *sampler = nullptr;
    const llama_vocab *vocab = nullptr;
    std::vector<llama_token> prompt, cache;
    ~Engine() {
        if (sampler) llama_sampler_free(sampler);
        if (ctx) llama_free(ctx);
        if (model) llama_model_free(model);
    }
    void clear() {
        llama_memory_clear(llama_get_memory(ctx), true);
        cache.clear();
    }
    void append(llama_token *tokens, int count) {
        if (llama_decode(ctx, llama_batch_get_one(tokens, count)) != 0) {
            clear();
            throw std::runtime_error("Local inference failed. Try a smaller model.");
        }
        cache.insert(cache.end(), tokens, tokens + count);
    }
    // Reuse a common prefix. Always evaluate the last prompt token for fresh logits.
    void prepare(const std::string &text, int budget, int seed) {
        prompt.resize(text.size() + 32);
        int n = llama_tokenize(vocab, text.data(), text.size(), prompt.data(), prompt.size(), false, true);
        if (n <= 0) throw std::runtime_error("Cannot tokenize input.");
        prompt.resize(n);
        if (n + budget > int(llama_n_ctx(ctx))) return;
        size_t same = 0;
        while (same < cache.size() && same + 1 < prompt.size() && cache[same] == prompt[same]) ++same;
        if (same < cache.size() && !llama_memory_seq_rm(llama_get_memory(ctx), 0, same, -1)) clear();
        else cache.resize(same);
        if (sampler) llama_sampler_free(sampler);
        sampler = llama_sampler_chain_init(llama_sampler_chain_default_params());
        llama_sampler_chain_add(sampler, llama_sampler_init_top_k(30));
        llama_sampler_chain_add(sampler, llama_sampler_init_penalties(80, 1.08f, 0, 0));
        llama_sampler_chain_add(sampler, llama_sampler_init_top_p(0.85f, 1));
        llama_sampler_chain_add(sampler, llama_sampler_init_temp(0.65f));
        llama_sampler_chain_add(sampler, llama_sampler_init_dist(seed));
    }
};
Engine &get(jlong handle) {
    if (!handle) throw std::runtime_error("Open a model first.");
    return *reinterpret_cast<Engine *>(handle);
}
std::string bytes(JNIEnv *env, jbyteArray buffer) {
    std::string value(env->GetArrayLength(buffer), '\0');
    env->GetByteArrayRegion(buffer, 0, value.size(), reinterpret_cast<jbyte *>(value.data()));
    return value;
}
void report(JNIEnv *env, const std::exception &error) {
    if (!env->ExceptionCheck()) env->ThrowNew(env->FindClass("java/lang/IllegalStateException"), error.what());
}
}
#define API(name) Java_io_github_stepenkoanatoli_aidealai_LocalAI_##name
extern "C" JNIEXPORT jlong JNICALL API(open)(JNIEnv *env, jclass, jbyteArray path, jint threads) {
    try {
        static std::once_flag init;
        std::call_once(init, [] { llama_backend_init(); });
        auto e = std::make_unique<Engine>();
        auto m = llama_model_default_params();
        m.n_gpu_layers = 0;
        m.use_mmap = true;
        m.use_extra_bufts = false; // avoid a second repacked copy on small devices
        e->model = llama_model_load_from_file(bytes(env, path).c_str(), m);
        if (!e->model) throw std::runtime_error("Cannot open model. Check your file or choose a smaller model.");
        auto c = llama_context_default_params();
        c.n_ctx = 2048;
        c.n_batch = c.n_ubatch = 64;
        c.n_threads = c.n_threads_batch = std::clamp<int>(threads, 1, 6);
        e->ctx = llama_init_from_model(e->model, c);
        if (!e->ctx) throw std::runtime_error("Not enough memory for this model.");
        e->vocab = llama_model_get_vocab(e->model);
        return reinterpret_cast<jlong>(e.release());
    } catch (const std::exception &ex) { report(env, ex); return 0; }
}
extern "C" JNIEXPORT jlong JNICALL API(parameters)(JNIEnv *env, jclass, jlong h) {
    try { return llama_model_n_params(get(h).model); }
    catch (const std::exception &ex) { report(env, ex); return 0; }
}
extern "C" JNIEXPORT jboolean JNICALL API(begin)(JNIEnv *env,jclass,jlong h,jbyteArray prompt,jint budget,jint seed) {
    try {
        auto &e = get(h);
        e.prepare(bytes(env,prompt),budget,seed);
        return e.prompt.size() + budget <= llama_n_ctx(e.ctx);
    } catch (const std::exception &ex) { report(env, ex); return false; }
}
extern "C" JNIEXPORT jboolean JNICALL API(feed)(JNIEnv *env,jclass,jlong h) {
    try {
        auto &e = get(h);
        size_t pending = e.prompt.size() - e.cache.size();
        if (pending) e.append(e.prompt.data() + e.cache.size(), std::min<size_t>(pending, 64));
        return e.prompt.size() == e.cache.size();
    } catch (const std::exception &ex) { report(env, ex); return false; }
}
extern "C" JNIEXPORT jbyteArray JNICALL API(next)(JNIEnv *env,jclass,jlong h) {
    try {
        auto &e = get(h);
        auto t = llama_sampler_sample(e.sampler, e.ctx, -1);
        if (llama_vocab_is_eog(e.vocab, t)) return nullptr;
        char buf[1024];
        int len = llama_token_to_piece(e.vocab, t, buf, sizeof(buf), 0, false);
        if (len < 0) throw std::runtime_error("Invalid generated token.");
        e.append(&t, 1);
        auto result = env->NewByteArray(len);
        if (result) env->SetByteArrayRegion(result, 0, len, reinterpret_cast<jbyte *>(buf));
        return result;
    } catch (const std::exception &ex) { report(env, ex); return nullptr; }
}
// Compare the model's next-token logits only for the simulation's four valid actions.
extern "C" JNIEXPORT jint JNICALL API(choice)(JNIEnv *env,jclass,jlong h) {
    try {
        auto &e = get(h);
        float *logits = llama_get_logits_ith(e.ctx, -1);
        int best = -1;
        float score = -INFINITY;
        for (int i = 0; i < 4; ++i) {
            char letter = char('A' + i);
            llama_token id;
            if (llama_tokenize(e.vocab, &letter, 1, &id, 1, false, false) != 1)
                throw std::runtime_error("This model cannot vote on A-D.");
            if (logits[id] > score) { score = logits[id]; best = i; }
        }
        if (best < 0) throw std::runtime_error("No valid choice.");
        return best;
    } catch (const std::exception &ex) { report(env, ex); return -1; }
}
extern "C" JNIEXPORT void JNICALL API(reset)(JNIEnv *env,jclass,jlong h) {
    try { get(h).clear(); } catch (const std::exception &ex) { report(env, ex); }
}
extern "C" JNIEXPORT void JNICALL API(release)(JNIEnv *,jclass,jlong h) {
    delete reinterpret_cast<Engine *>(h);
}
