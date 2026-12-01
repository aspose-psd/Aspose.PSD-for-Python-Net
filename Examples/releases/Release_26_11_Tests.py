import os

import pytest
from aspose.psd import Image
from aspose.psd.fileformats.ai import AiImage
from aspose.psd.fileformats.png import PngColorType
from aspose.psd.fileformats.psd import PsdImage
from aspose.psd.fileformats.psd.layers.layerresources import LiFeDataSource
from aspose.psd.fileformats.psd.layers.smartobjects import SmartObjectLayer
from aspose.psd.fileformats.psd.layers.smartfilters import DisplacementMethod, UndefinedAreas, DisplaceSmartFilter
from aspose.psd.imageloadoptions import PsdLoadOptions
from aspose.psd.imageoptions import PngOptions, PsdOptions
from aspose.pycore import cast, as_of, is_assignable

from utils.BaseTests import BaseTests
from utils.Comparison import Comparison
from utils.LicenseHelper import LicenseHelper

class Release_26_11_Tests(BaseTests):
    @pytest.fixture(scope="session", autouse=True)
    def execute_before_any_test(self):
        LicenseHelper.set_license()

    # Implement rendering functionality for Displace smart filter.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2837
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-350
    def PSDNET2837Test(self):
        sourceFile = self.GetFileInBaseFolder("no_displace_filter.psd")
        outputFilePng = self.GetFileInOutputFolder("output_displace_filter.png")
        referenceFilePng = self.GetFileInBaseFolder("output_displace_filter.png")
        displaceMapPath = self.GetFileInBaseFolder("displace_map.psd")

        with PsdImage.load(sourceFile) as img:
            psdImage = cast(PsdImage, img)
            smartObj = cast(SmartObjectLayer, psdImage.layers[1])

            displace = DisplaceSmartFilter(displaceMapPath, True)
            displace.horizontal_scale = 12.5
            displace.vertical_scale = 15.0
            displace.displacement_method = DisplacementMethod.TILE
            displace.undefined_areas = UndefinedAreas.WRAP_AROUND

            displace.apply(smartObj)
            smartObj.smart_filters.update_resource_values()
            smartObj.update_modified_content()

            pngOptions = PngOptions()
            pngOptions.color_type = PngColorType.TRUECOLOR_WITH_ALPHA
            psdImage.save(outputFilePng, pngOptions)

        Comparison.CheckAgainstEthalon(outputFilePng, referenceFilePng, 0)

    # Add support for two main colors for effects, like bevel and emboss.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2878
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-351
    def PSDNET2878Test(self):
        sourceFile1 = self.GetFileInBaseFolder("file_1.psd")
        outputFilePng1 = self.GetFileInOutputFolder("output_1.png")
        referenceFilePng1 = self.GetFileInBaseFolder("output_1.png")
        sourceFile2 = self.GetFileInBaseFolder("file_2.psd")
        outputFilePng2 = self.GetFileInOutputFolder("output_2.png")
        referenceFilePng2 = self.GetFileInBaseFolder("output_2.png")

        loadOpt = PsdLoadOptions()
        loadOpt.load_effects_resource = True

        pngOpt = PngOptions()
        pngOpt.color_type = PngColorType.TRUECOLOR_WITH_ALPHA

        with PsdImage.load(sourceFile1, loadOpt) as img:
            psdImage = cast(PsdImage, img)
            psdImage.save(outputFilePng1, pngOpt)

        with PsdImage.load(sourceFile2, loadOpt) as img:
            psdImage = cast(PsdImage, img)
            psdImage.save(outputFilePng2, pngOpt)

        Comparison.CheckAgainstEthalon(outputFilePng1, referenceFilePng1, 0)
        Comparison.CheckAgainstEthalon(outputFilePng2, referenceFilePng2, 0)

    # Null Reference when opening specific .ai files.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2893
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-352
    def PSDNET2893Test(self):
        sourceFile = self.GetFileInBaseFolder("inMailX.ai")
        outputFilePath = self.GetFileInOutputFolder("inMailX.png")
        referenceFilePath = self.GetFileInBaseFolder("inMailX.png")

        with AiImage.load(sourceFile) as img:
            aiImage = cast(AiImage, img)
            aiImage.save(outputFilePath, PngOptions())

        Comparison.CheckAgainstEthalon(outputFilePath, referenceFilePath, 0)

    # SmartObjectLayer RelinkToFile does not support Chinese characters in the path.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2786
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-353
    def PSDNET2786Test(self):
        inputFilePath = self.GetFileInBaseFolder("TestWithSmart.psd")
        fileForRelink = self.GetFileInBaseFolder("狼吃东西.png")
        outputPath = self.GetFileInOutputFolder("PSDNET2786_output.psd")

        loadOpt = PsdLoadOptions()
        loadOpt.load_effects_resource = True
        loadOpt.allow_non_changed_layer_repaint = True

        with PsdImage.load(inputFilePath, loadOpt) as img:
            psdImage = cast(PsdImage, img)
            smartObjectLayer = cast(SmartObjectLayer, psdImage.layers[1])
            if smartObjectLayer is None:
                raise Exception("Second layer should be a SmartObjectLayer")
            smartObjectLayer.relink_to_file(fileForRelink)

            source = cast(LiFeDataSource, smartObjectLayer.contents_source)

            correctedValue = fileForRelink.replace('\\', '/')
            if not source.full_path.endswith(correctedValue):
                raise Exception("Test is broken")

            psdImage.save(outputPath, PsdOptions())
            os.remove(outputPath)

    # [AI Format] The rendering issue on exporting AI format (2020).
    # https://issue.saltov.dynabic.com/issues/PSDNET-2267
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-354
    def PSDNET2267Test(self):
        sourceFile = self.GetFileInBaseFolder("ex_all_in_one.ai")
        outputFilePath = self.GetFileInOutputFolder("ex_all_in_one.png")
        referenceFilePath = self.GetFileInBaseFolder("ex_all_in_one.png")

        with AiImage.load(sourceFile) as img:
            image = cast(AiImage, img)
            image.save(outputFilePath, PngOptions())

        Comparison.CheckAgainstEthalon(outputFilePath, referenceFilePath, 0)

    # Image saving failed when exporting PSD file.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2141
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-355
    def PSDNET2141Test(self):
        sourceFile = self.GetFileInBaseFolder("ShimadzuLetterhead100.psd")
        outputFile = self.GetFileInOutputFolder("output_PSDNET2141.png")

        with Image.load(sourceFile) as img:
            img.save(outputFile, PngOptions())

        with open(outputFile, "rb") as f:
            data = f.read()
            assert len(data) > 0, "Output PNG file should have content."

        with Image.load(outputFile) as img2:
            assert img2 is not None and as_of(img2, PsdImage) is not None, "Loaded image should not be null."

        os.remove(outputFile)

    # Incorrect rendering of specific AI file.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2894
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-356
    def PSDNET2894Test(self):
        sourceFile = self.GetFileInBaseFolder("inMailX.ai")
        outputFilePath = self.GetFileInOutputFolder("inMailX.png")
        referenceFilePath = self.GetFileInBaseFolder("inMailX.png")

        with AiImage.load(sourceFile) as img:
            aiImage = cast(AiImage, img)
            aiImage.save(outputFilePath, PngOptions())

        Comparison.CheckAgainstEthalon(outputFilePath, referenceFilePath, 0)

    # [AI Format] Fixing rendering issue with embedded images and fill paths.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2881
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-357
    def PSDNET2881Test(self):
        sourceFile = self.GetFileInBaseFolder("ex_all_in_one.ai")
        outputFilePath = self.GetFileInOutputFolder("ex_all_in_one.png")
        referenceFilePath = self.GetFileInBaseFolder("ex_all_in_one.png")

        with AiImage.load(sourceFile) as img:
            aiImage = cast(AiImage, img)
            aiImage.save(outputFilePath, PngOptions())

        Comparison.CheckAgainstEthalon(outputFilePath, referenceFilePath, 0)

#LicenseHelper.set_license()
#a = Release_26_11_Tests()
#a.PSDNET2881Test()
