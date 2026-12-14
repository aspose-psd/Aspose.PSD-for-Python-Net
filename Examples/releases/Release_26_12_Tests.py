import pytest
from aspose.psd import Image, CancelToken
from aspose.psd.coreexceptions import CancelRequestedException
from aspose.psd.fileformats.png import PngColorType
from aspose.psd.fileformats.psd import PsdImage, ColorModes, PsdVersion
from aspose.psd.fileformats.ai import AiImage
from aspose.psd.fileformats.psd.layers.smartfilters import EmbossSmartFilter
from aspose.psd.fileformats.psd.layers.smartobjects import SmartObjectLayer
from aspose.psd.imageloadoptions import PsdLoadOptions
from aspose.psd.imageoptions import PngOptions, PsdOptions
from aspose.pycore import cast

from utils.BaseTests import BaseTests
from utils.Comparison import Comparison
from utils.LicenseHelper import LicenseHelper


class Release_26_12_Tests(BaseTests):
    @pytest.fixture(scope="session", autouse=True)
    def execute_before_any_test(self):
        LicenseHelper.set_license()

    # Implement rendering functionality for Emboss smart filter.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2919
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-359
    def PSDNET2919Test(self):
        source_file = self.GetFileInBaseFolder("no_filter.psd")
        output_file = self.GetFileInOutputFolder("output_no_filter.png")
        reference_file = self.GetFileInBaseFolder("output_no_filter.png")

        load_opt = PsdLoadOptions()
        load_opt.load_effects_resource = True

        with PsdImage.load(source_file, load_opt) as img:
            psd_image = cast(PsdImage, img)
            smart_obj = cast(SmartObjectLayer, psd_image.layers[1])

            emboss = EmbossSmartFilter()
            emboss.angle = 45
            emboss.height = 2
            emboss.amount = 70

            emboss.apply(smart_obj)
            smart_obj.smart_filters.update_resource_values()
            smart_obj.update_modified_content()

            png_opt = PngOptions()
            png_opt.color_type = PngColorType.TRUECOLOR_WITH_ALPHA
            psd_image.save(output_file, png_opt)

        Comparison.CheckAgainstEthalon(output_file, reference_file, 0)

    # Add support for Contour element for Bevel&Emboss effect.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2885
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-360
    def PSDNET2885Test(self):
        source_file = self.GetFileInBaseFolder("file_ringdouble.psd")
        output_file = self.GetFileInOutputFolder("output_ringdouble.png")
        reference_file = self.GetFileInBaseFolder("output_ringdouble.png")

        load_opt = PsdLoadOptions()
        load_opt.load_effects_resource = True

        png_opt = PngOptions()
        png_opt.color_type = PngColorType.TRUECOLOR_WITH_ALPHA

        with PsdImage.load(source_file, load_opt) as img:
            psd_image = cast(PsdImage, img)
            psd_image.save(output_file, png_opt)

        Comparison.CheckAgainstEthalon(output_file, reference_file, 0)

    # Add support for Texture element for Bevel&Emboss effect.
    # https://issue.saltov.dynabic.com/issues/PSDNET-2902
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-361
    def PSDNET2902Test(self):
        source_file = self.GetFileInBaseFolder("file.psd")
        output_file = self.GetFileInOutputFolder("output.png")
        reference_file = self.GetFileInBaseFolder("output.png")

        load_opt = PsdLoadOptions()
        load_opt.load_effects_resource = True

        png_opt = PngOptions()
        png_opt.color_type = PngColorType.TRUECOLOR_WITH_ALPHA

        with PsdImage.load(source_file, load_opt) as img:
            psd_image = cast(PsdImage, img)
            psd_image.save(output_file, png_opt)

        Comparison.CheckAgainstEthalon(output_file, reference_file, 0)

    # The specified combination of color mode and compression method are not supported.
    # https://issue.saltov.dynabic.com/issues/PSDNET-1899
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-362
    def PSDNET1899Test(self):
        bits = [8, 16]
        for bit in bits:
            source_file = self.GetFileInBaseFolder(f"0479pr-1Color-{bit}bit.psd")
            output_png = self.GetFileInOutputFolder(f"output_PSDNET1899_{bit}bit.png")
            output_psd = self.GetFileInOutputFolder(f"output_PSDNET1899_{bit}bit.psd")
            ref_png = self.GetFileInBaseFolder(f"output_PSDNET1899_{bit}bit.png")
            ref_psd = self.GetFileInBaseFolder(f"output_PSDNET1899_{bit}bit.psd")

            png_opt = PngOptions()
            png_opt.color_type = PngColorType.TRUECOLOR_WITH_ALPHA

            psd_opt = PsdOptions()
            psd_opt.color_mode = ColorModes.RGB
            psd_opt.channel_bits_count = bit

            with Image.load(source_file) as img:
                img.save(output_png, png_opt)
                img.save(output_psd, psd_opt)

            Comparison.CheckAgainstEthalon(output_png, ref_png, 0)
            Comparison.CheckAgainstEthalon(output_psd, ref_psd, 0)

        self.remove_all_unzipped_files()

    # Add cancellation token support to the Load and Save Options.
    # https://issue.saltov.dynabic.com/issues/PSDNET-950
    # https://issue.saltov.dynabic.com/issues/PSDPYTHON-363
    def PSDNET950Test(self):
        self.PSDNET950Test_Load()
        self.PSDNET950Test_Save()

    def PSDNET950Test_Load(self):
        source_file = self.GetFileInBaseFolder("PRUEBA_PSB_COMPRESSED.psb")

        load_log = []
        load_token = CancelToken()
        load_token.cancel()
        load_opt = PsdLoadOptions()
        load_opt.cancel_token = load_token

        load_exception_thrown = False
        error_message = ""

        try:
            load_log.append("Starting load...")
            with PsdImage.load(source_file, load_opt) as img:
                load_log.append("Loading is complete")
        except Exception as e:
            load_exception_thrown = True
            load_log.append("Loading exception thrown")
            exFired = self.CancelRequestedExceptionFound(e)
            if exFired == False:
                error_message = "Test failed not with Cancel Exception"

        print('\n'.join(load_log))

        if not load_exception_thrown:
            raise Exception("Loading of file was completed, but should be thrown CancelRequestedException")
        if error_message:
            raise Exception(error_message)

        self.remove_all_unzipped_files()

    def PSDNET950Test_Save(self):
        source_file = self.GetFileInBaseFolder("PRUEBA_PSB_COMPRESSED.psb")
        output_file = self.GetFileInOutputFolder("PRUEBA_PSB_COMPRESSED.psb")

        save_log = []
        save_token = CancelToken()
        save_token.cancel()
        save_exception_thrown = False
        error_message = ""

        with PsdImage.load(source_file) as img:
            loaded_image = cast(PsdImage, img)
            try:
                save_log.append("Starting saving")
                psd_opt = PsdOptions()
                psd_opt.psd_version = PsdVersion.PSB
                psd_opt.cancel_token = save_token
                loaded_image.save(output_file, psd_opt)
                save_log.append("Saving completed")
                save_exception_thrown = False
            except Exception as e:
                save_exception_thrown = True
                save_log.append("Saving exception thrown")
                exFired = self.CancelRequestedExceptionFound(e)
                if exFired == False:
                    error_message = "Test failed not with Cancel Exception"


        print('\n'.join(save_log))

        if not save_exception_thrown:
            raise Exception("Saving of file was completed, but should be thrown CancelRequestedException")
        if error_message:
            raise Exception(error_message)

        self.remove_all_unzipped_files()

    def CancelRequestedExceptionFound(self, ex):
        while ex is not None:
            if "CancelRequestedException" in str(ex):
                return True
        return False