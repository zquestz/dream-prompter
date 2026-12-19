"""Nano Banana 3 image generation and editing through Replicate."""

import io
from typing import Any

from i18n import _

from . import (
    BaseModel,
    ModelCapability,
    OutputFormat,
    ParameterDefinition,
    ParameterMode,
    ParameterType,
    register_model,
)


class NanoBanana3Model(BaseModel):
    """Google's Nano Banana 3 model implementation for Replicate"""

    @property
    def capabilities(self) -> ModelCapability:
        """Nano Banana 3 supports editing and generation"""
        return ModelCapability.BOTH

    @property
    def default_output_format(self) -> OutputFormat:
        """Default output format for generated images"""
        return OutputFormat.JPEG

    @property
    def description(self) -> str:
        """Model description"""
        return _("Google's image model with transparency and up to 8K output")

    @property
    def display_name(self) -> str:
        """Human-readable model name"""
        return _("Nano Banana 3")

    @property
    def max_file_size_mb(self) -> int:
        """Plugin size limit per reference file in MiB, not GIMP exports."""
        return 10

    @property
    def max_reference_images(self) -> int:
        """Plugin input limit. Edits reserve one slot for the GIMP export."""
        return 14

    @property
    def name(self) -> str:
        """Model name/identifier"""
        return "google/nano-banana-3"

    @property
    def supported_mime_types(self) -> list[str]:
        """Input formats accepted by the plugin for this model."""
        return ["image/png", "image/jpeg", "image/webp"]

    @property
    def transparent_output_format(self) -> OutputFormat:
        """Transparent images and cutouts always use PNG."""
        return OutputFormat.PNG

    def build_edit_input(
        self,
        prompt: str,
        main_image,
        reference_images: list | None = None,
        user_settings: dict[str, Any] | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """Match the aspect ratio of the GIMP image or selected region."""
        if isinstance(main_image, bytes):
            main_image = io.BytesIO(main_image)
            main_image.name = "image.png"

        # Nano Banana 3 takes its aspect ratio from the last input image.
        kwargs["aspect_ratio"] = "match_input_image"
        return self.build_generation_input(
            prompt,
            reference_images=[*(reference_images or []), main_image],
            user_settings=user_settings,
            **kwargs,
        )

    def build_generation_input(
        self,
        prompt: str,
        reference_images: list | None = None,
        user_settings: dict[str, Any] | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """Build a request using validated settings and overrides."""
        params = self.build_parameters_dict({**(user_settings or {}), **kwargs})
        if (
            not reference_images
            and params["aspect_ratio"] == "match_input_image"
        ):
            params["aspect_ratio"] = "1:1"
        if params["transparent_background"]:
            params["output_format"] = self.transparent_output_format.value

        return {
            "prompt": prompt,
            "image_input": reference_images or [],
            **params,
        }

    def get_parameter_definitions(self) -> list[ParameterDefinition]:
        """Get list of configurable parameters for Nano Banana 3"""
        return [
            ParameterDefinition(
                name="resolution",
                param_type=ParameterType.CHOICE,
                default_value="1K",
                label=_("Resolution"),
                description=_(
                    "Resolution of the generated image. "
                    "Higher resolutions take longer to generate."
                ),
                choices=["1K", "2K", "4K", "8K"],
                supported_modes=[ParameterMode.BOTH],
            ),
            ParameterDefinition(
                name="aspect_ratio",
                param_type=ParameterType.CHOICE,
                default_value="match_input_image",
                label=_("Aspect Ratio"),
                description=_(
                    "Choose a ratio or match the last reference image. "
                    "Without a reference, matching gives a square image."
                ),
                choices=[
                    "match_input_image",
                    "1:1",
                    "2:3",
                    "3:2",
                    "3:4",
                    "4:3",
                    "4:5",
                    "5:4",
                    "9:16",
                    "16:9",
                    "21:9",
                ],
                choice_labels={"match_input_image": _("Match last reference")},
                supported_modes=[ParameterMode.GENERATE],
            ),
            ParameterDefinition(
                name="output_format",
                param_type=ParameterType.CHOICE,
                default_value="jpg",
                label=_("Output Format"),
                description=_("Format of the output image"),
                choices=["jpg", "png"],
                supported_modes=[ParameterMode.BOTH],
            ),
            ParameterDefinition(
                name="transparent_background",
                param_type=ParameterType.BOOLEAN,
                default_value=False,
                label=_("Transparent Background"),
                description=_(
                    "Use a transparent PNG. For edits, describe what to keep."
                ),
                supported_modes=[ParameterMode.BOTH],
            ),
            ParameterDefinition(
                name="thinking_level",
                param_type=ParameterType.CHOICE,
                default_value="medium",
                label=_("Thinking Level"),
                description=_("Lower thinking levels speed up generation."),
                choices=["high", "medium", "minimal"],
                choice_labels={
                    "high": _("High"),
                    "medium": _("Medium"),
                    "minimal": _("Minimal"),
                },
                supported_modes=[ParameterMode.BOTH],
            ),
        ]


nano_banana_3 = NanoBanana3Model()
register_model(nano_banana_3)
