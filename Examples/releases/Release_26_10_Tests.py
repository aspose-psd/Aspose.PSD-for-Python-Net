from datetime import datetime

import pytest
from aspose.psd.fileformats.core.blending import BlendMode
from aspose.psd.fileformats.png import PngColorType
from aspose.psd.fileformats.psd import PsdImage
from aspose.psd.fileformats.psd.layers.filllayers import FillLayer
from aspose.psd.fileformats.psd.layers.fillsettings import IColorFillSettings
from aspose.psd.fileformats.psd.layers.layereffects import BevelEmbossEffect
from aspose.psd.imageloadoptions import PsdLoadOptions, PngLoadOptions
from aspose.psd import Color
from aspose.psd.imageoptions import PngOptions
from aspose.pycore import cast

from utils.BaseTests import BaseTests
from utils.Comparison import Comparison
from utils.LicenseHelper import LicenseHelper


class Release_26_10_Tests(BaseTests):
    @pytest.fixture(scope="session", autouse=True)
    def execute_before_any_test(self):
        LicenseHelper.set_license()

    # Out of Memory Error When Saving PSD File After Editing.
    # https://issue.saltov.dynabic.com/issues/PSDNET-1925
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-346
    def PSDNET1925Test(self):
        file_name = self.GetFileInBaseFolder("Lower Ground Floor.psd")
        out_file_name = self.GetFileInOutputFolder("out_LowerGroundFloor.psd")
        reference_file = self.GetFileInBaseFolder("out_LowerGroundFloor.psd")

        load_opt = PsdLoadOptions()
        with PsdImage.load(file_name, load_opt) as img:
            psd_image = cast(PsdImage, img)
            for layer in psd_image.layers:
                if layer.name != "Layer 1":
                    fill_layer = cast(FillLayer, layer)
                    if fill_layer is not None:
                        settings = cast(IColorFillSettings, fill_layer.fill_settings)
                        if settings is not None:
                            settings.color = Color.from_name("White")
                            fill_layer.update()
                            break
            psd_image.save(out_file_name, True)

        Comparison.CheckAgainstEthalon(out_file_name, reference_file, 0)
        self.remove_all_unzipped_files()

    # Implement Bevel & Emboss Layer Effect.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2658
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-347
    def PSDNET2658Test(self):
        source_file = self.GetFileInBaseFolder("file.psd")
        output_file_png = self.GetFileInOutputFolder("output.png")
        reference_file_png = self.GetFileInBaseFolder("output.png")

        load_opt = PsdLoadOptions()
        load_opt.load_effects_resource = True

        with PsdImage.load(source_file, load_opt) as img:
            psd_image = cast(PsdImage, img)
            bevel_emboss_effect = cast(BevelEmbossEffect, psd_image.layers[1].blending_options.effects[0])
            bevel_emboss_effect.opacity = 0
            bevel_emboss_effect.blend_mode = BlendMode.DARKER_COLOR
            pngOpt = PngOptions()
            pngOpt.color_type = PngColorType.TRUECOLOR_WITH_ALPHA
            psd_image.save(output_file_png, PngOptions())

        Comparison.CheckAgainstEthalon(output_file_png, reference_file_png, 0)

    # Fix handling of IsRawDataAvailable property and related LoadRawData functionality.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2831
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-348
    def PSDNET2831Test(self):
        test_cases = [
            {"srcFileName": "HasCompositeData.psd", "hasCompositeData": True},
            {"srcFileName": "NoCompositeData.psd", "hasCompositeData": False},
        ]

        for tc in test_cases:
            source_file = self.GetFileInBaseFolder(tc["srcFileName"])
            with PsdImage.load(source_file) as img:
                psd_image = cast(PsdImage, img)
                assert psd_image.is_raw_data_available == tc["hasCompositeData"]
