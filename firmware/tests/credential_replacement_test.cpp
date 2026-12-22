// Host fixtures: old credential rejected by a rebuilt server, then replaced.
#define KICKBAC_AUTH_ADAPTER_LIBRARY 1
#include "persistent_auth_adapter_test.cpp"

static void boot() { reboot_ram(); device_restore_saved_auth(); }
int main() {
    const std::string old_token(43, 'x'), new_token(43, 'n');
    Preferences::memory() = Preferences::Memory{};
    save_fixture_auth();
    const auto old_blob = Preferences::memory().blob;

    // 1. Loaded credential: a replacement frame is not accepted.
    boot();
    Serial.input = "KBA1" + new_token;
    device_probe_loop();
    assert(credential.ready() && old_token == credential.token());
    assert(Preferences::memory().blob == old_blob && !Preferences::memory().blocked);

    // 2. Server rejects the old credential: cleared and persistently blocked.
    boot();
    device_probe_loop();
    fixture_now = 10000; fixture_status = 401;
    device_probe_loop();
    assert(failed && !credential.ready() && Preferences::memory().blocked);

    // 3. Same power session: still refuses a replacement until restart.
    Serial.input = "KBA1" + new_token;
    device_probe_loop();
    assert(!credential.ready() && Preferences::memory().blob == old_blob);

    // 4. After restart the block holds, and the explicit save is accepted.
    boot();
    assert(!credential.ready() && Preferences::memory().blocked);
    Serial.input = "KBA1" + new_token;
    device_probe_loop();
    assert(credential.ready() && new_token == credential.token());
    assert(!Preferences::memory().blocked && Preferences::memory().blob != old_blob);

    // 5. Another restart loads the new credential and authenticates unaided.
    boot();
    assert(credential.ready() && new_token == credential.token() && Serial.input.empty());
    fixture_token_char() = 'n'; // server now expects only the new credential
    device_probe_loop();
    assert(!failed && heartbeats == 1 && polls == 1 && fixture_upload_payloads.empty());
    for (const auto& line : fixture_lines)
        assert(line.find(old_token) == std::string::npos && line.find(new_token) == std::string::npos);
    std::cout << "PASS: reject -> block -> restart -> replace -> restart -> authenticated\n";
}
