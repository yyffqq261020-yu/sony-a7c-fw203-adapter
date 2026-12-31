# Experimental Spanish / English localization — FW 2.03

**Use at your own risk.** This is an independent experimental contribution, with no warranty and no Sony endorsement. A successful test on one camera does not establish safety on every unit or every feature combination. Complete recovery from a boot failure has not been verified. Existing project precautions and license terms apply.

Original project: [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin). FW 2.03 adapter: [yyffqq261020-yu/sony-a7c-fw203-adapter](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter). Independent localization source: [sony-a7c-fw203-es-en](https://github.com/VancisRoda/sony-a7c-fw203-es-en), commit `305bf9aa19ef133e30b5ad8183e56ede56ca7778`. Preserve [LICENSE](../LICENSE), [NOTICE](../NOTICE), [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) and component-specific notices. No modified module binaries are redistributed by this contribution.

## What this adds

The [offline toolkit](../experimental/localization_es_en/) generates Spanish or English variants of the twelve v1.2.0 modules, including **OpenGate32.mod** and its checks, warnings and error messages. The ten default modules and two optional modules stay separate. Titles, options and reviewed UI strings use bounded printable ASCII; Spanish accents and some long words are abbreviated to fit the original byte slots. ON/OFF, numeric codes and format identifiers remain unchanged.

The original persistent base is deliberately excluded from generated packages. Loader-owned labels such as `Mods`, `< Back` and `Mod Status` therefore stay in English. Translating those labels would involve the internal loader and is outside this SD-only contribution. Changing Sony's native menu language does not switch between these two module variants.

Module sizes, entries, hooks, relocations and non-text bytes are preserved; only declared text slots and their FNV integrity sums change. No capture mode, firmware address, bit depth, OpenGate restriction or hot-pixel correction is added. The original base installer must keep its original files and manifests; do not bypass its integrity checks to install translations.

## Validation and limits

- Offline tests verify both catalogs, exact original inputs, text bounds, checksums, unchanged bytes/metadata, deterministic ZIPs and the absence of base payloads or installers in the generated packages.
- Partial ARM tests use the **unchanged original loader**: twelve module reads, twenty-seven menu scenarios and seventeen available entry prefixes per language, stopping at mocked firmware boundaries. This is not a full boot or Sony display-renderer test.
- **Hardware report:** one owner of an original Sony α7C / ILCE-7C on FW 2.03 reported successful boot and Spanish Mods menu use after replacing eleven modules through the SD reader, including OpenGate32.mod. The already-working v1.2.0 persistent base was not rewritten for that language trial.
- This is an owner report, not an independently instrumented certification or exhaustive validation of all eleven functions. English has offline/partial ARM evidence, **not a reported physical-camera test**. SoftSkinMenu was not installed during the Spanish trial. OpenGate's inclusion in the translated menu does not establish an additional recording-validation result.

The [hardware report](../experimental/localization_es_en/HARDWARE_REPORT.json) lists only the model, versions, scope and reproducible module hashes. It contains no personal media, device serial, card identifiers, host paths, network details or raw computer logs.

## Generate locally

Requires Python 3.10+. Building uses the standard library only. From the repository root, obtain the two original [v1.2.0 release assets](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.2.0):

- `a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip`
- `a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip`

```text
python -I -S experimental/localization_es_en/build_sd.py --main original-main.zip --optional original-optional.zip --lang es --out output-es
python -I -S experimental/localization_es_en/build_sd.py --main original-main.zip --optional original-optional.zip --lang en --out output-en
```

Replace the two input names with the original downloaded files. The builder refuses mismatched ZIP/component hashes and existing output files. `--lang all` generates both variants for separate review. The resulting ZIPs contain `sd_card_files/mods/` (ten default modules), `optional_mods/` (two optional modules), provenance, checksums and notices. They contain no `core.bin`, base payload, LUT binary, USB installer or card writer. Review `CANDIDATE.json` and `LOCALIZATION.json` before any hardware trial.

## Existing working v1.2.0 base only: controlled SD trial

This is not a first-installation method. Confirm the original ILCE-7C, FW 2.03 and a working v1.2.0 adapter before using it. Follow the existing [SD update precautions](V120_INSTALL.md) and [optional-module precautions](V120_OPTIONAL.md).

1. Before shutdown, confirm OpenGate is ordinary `OFF` in full-frame still-photo P live view. Stop on `OFF(130)`, rollback or an unknown state. If Soft Skin is installed, also turn off its native Sony effect before disabling or replacing it. Wait until card writes finish; power off, wait for the access light to go out, then remove the battery for at least 30 seconds.
2. Use a card reader. Identify the card and preserve its original modules and personal files. Check existing module hashes against the original release. Unknown or mixed modules require review; do not overwrite them blindly.
3. Select **one** language. Replace only matching default `.mod` files in the card's `mods/` directory. Replace an optional module only if deliberately selected and already understood. Do not install both languages together or add SoftSkinMenu merely because it is present in the optional folder. Preserve `ZVC` and every unrelated file. Do not run the base installer.
4. Verify the copied hashes against the generated `SHA256SUMS.txt`, safely eject, reinstall the card and battery while off, and cold-boot. Wait 10–20 seconds. Check translated labels, a normal photo/playback and the touch functions before another OpenGate recording trial. Sony's menu language can be chosen separately; actual glyph rendering still needs checking on the unit.
5. To revert a successful trial, shut down normally with optional settings restored, then replace only the changed modules with their exact preserved originals via the reader. This restores SD module files, not the internal firmware/base. Removing the card or using `A7C_OFF` does not uninstall the base and is not a guaranteed recovery from a body that cannot boot.

If startup, recording or shutdown differs from expected behavior, stop and retain the exact message. Avoid repeated writes or forced power cycles as troubleshooting.

## Repeat the offline checks

```text
python -I -S experimental/localization_es_en/tests/test_sd_package.py --main original-main.zip --optional original-optional.zip
```

For the optional emulator tests, use a separate Python environment with the pinned, hash-checked `experimental/localization_es_en/requirements-emulation.txt`. The emulator tests never contact a device:

```text
python -m pip install --require-hashes --only-binary=:all: --no-deps -r experimental/localization_es_en/requirements-emulation.txt
python -I experimental/localization_es_en/tests/test_original_loader.py --main original-main.zip --optional original-optional.zip
```

## Español

**Versión experimental: uso bajo tu propio riesgo y sin garantía.** Está dirigida exclusivamente a la α7C original ILCE-7C, FW 2.03, con una base v1.2.0 ya operativa. La localización incluye OpenGate, pero no cambia sus restricciones, agrega formatos ni corrige los puntos de color. Las licencias y atribuciones originales se conservan; no hay vínculo ni aprobación de Sony.

Un propietario informó que los once módulos de la prueba arrancaron y mostraron el menú en español. No se reescribió la base durante esa prueba. Es un resultado limitado a ese cuerpo: el inglés no tiene aún prueba física reportada, no se verificaron exhaustivamente todas las funciones ni se acreditó recuperación completa ante un fallo de arranque.

Elegí `--lang es` o `--lang en` en la PC. Los módulos no cambian de idioma desde el menú de Sony. Los rótulos del cargador como `< Back` y `Mod Status` siguen en inglés porque este aporte no incluye el cargador interno.

Para una prueba por tarjeta: primero verificá OpenGate en `OFF` normal, apagá y esperá que cese la actividad. Conservá los originales; identificá la SD y sustituí únicamente los `.mod` previstos de **un** idioma. Los opcionales permanecen separados. Verificá hashes, expulsá con seguridad y comprobá arranque, menú, foto/reproducción y funciones táctiles antes de grabar otra prueba OpenGate. No ejecutes el instalador de la base ni modifiques su manifiesto. Volver a los `.mod` originales permite revertir la traducción por SD en una cámara operativa; no equivale a recuperar un cuerpo que no arranca.
