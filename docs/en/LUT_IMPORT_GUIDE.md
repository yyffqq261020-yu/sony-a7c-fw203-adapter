# Import external looks

Look Picker reads ZVLOOK01 bundles in the card's `ZVC/` folder. Keep the supplied `a7c_extra_11.bin` and your own bundles. A raw .cube file cannot be loaded directly.

## Make and check a bundle on the computer

Use the included upstream tool and your own LUTs. With the Python environment active, run these from the kit folder. Use a new output filename to avoid overwriting an existing file.

```sh
python a7c_pack_lut_bundle.py pack --output travel.bin "warm.cube:Warm" "cool.cube:Cool"
python a7c_pack_lut_bundle.py inspect travel.bin
```

Check that the expected names and count appear. Use 1–18 looks per bundle and up to 12 bundles. For more options, run `python a7c_pack_lut_bundle.py pack --help`. Preserve the original LUT credits and licenses.

## Load it in Look Picker

After the shutdown and backup steps in [the card guide](UPGRADE_AND_FAQ.md), copy the checked .bin file into the existing `ZVC/` at the card root using a reader. Verify the copy, safely eject and cold start. Open Mods → Look Picker and select the import tab. Pick the bundle and check the preview. If none appears, confirm the directory name and inspect the file again. Keep personal filters when updating.

The FW 2.03 English port includes the external bundle discovery fix. The included 11-look bundle is unchanged from the author’s [v1.2.0 package](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.2.0).
