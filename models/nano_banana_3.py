"""
Nano Banana 3 model implementation
Google's image generation and editing model with native transparent
backgrounds, object cutouts, and output up to 8K.
Available through Replicate API
"""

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
        return _(
            "Google's image generation and editing model with native "
            "transparent backgrounds, object cutouts, and output up to 8K"
        )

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
        """Maximum number of reference images for generation"""
        return 14

    @property
    def max_reference_images_edit(self) -> int:
        """Maximum number of reference images for editing"""
        return 13

    @property
    def name(self) -> str:
        """Model name/identifier"""
        return "google/nano-banana-3"

    @property
    def supported_mime_types(self) -> list[str]:
        """Input formats accepted by the plugin for this model."""
        return ["image/png", "image/jpeg", "image/webp"]

    def build_edit_input(
        self,
        prompt: str,
        main_image,
        reference_images: list | None = None,
        user_settings: dict[str, Any] | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """
        Build input dictionary for image editing

        Args:
            prompt: Text prompt for editing
            main_image: Main image to edit (file object or bytes)
            reference_images: Optional list of reference image file objects
            user_settings: User's saved settings for this model
            **kwargs: Additional parameters (override user_settings)

        Returns:
            Dictionary of input parameters for the Replicate API
        """
        image_input = []

        if isinstance(main_image, bytes):
            image_input.append(io.BytesIO(main_image))
        else:
            image_input.append(main_image)

        if reference_images:
            image_input.extend(
                reference_images[: self.max_reference_images_edit]
            )

        params = self.build_parameters_dict(user_settings or {})

        for key, value in kwargs.items():
            if key in params:
                params[key] = value

        model_input = {
            "prompt": prompt,
            "image_input": image_input,
            "resolution": params.get("resolution", "1K"),
            "aspect_ratio": "match_input_image",
            "output_format": params.get("output_format", "jpg"),
            "thinking_level": params.get("thinking_level", "high"),
            "transparent_background": params.get(
                "transparent_background", False
            ),
        }

        return model_input

    def build_generation_input(
        self,
        prompt: str,
        reference_images: list | None = None,
        user_settings: dict[str, Any] | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """
        Build input dictionary for image generation

        Args:
            prompt: Text prompt for generation
            reference_images: Optional list of reference image file objects
            user_settings: User's saved settings for this model
            **kwargs: Additional parameters (override user_settings)

        Returns:
            Dictionary of input parameters for the Replicate API
        """
        params = self.build_parameters_dict(user_settings or {})

        for key, value in kwargs.items():
            if key in params:
                params[key] = value

        model_input = {
            "prompt": prompt,
            "image_input": reference_images or [],
            "resolution": params.get("resolution", "1K"),
            "aspect_ratio": params.get("aspect_ratio", "1:1"),
            "output_format": params.get("output_format", "jpg"),
            "thinking_level": params.get("thinking_level", "high"),
            "transparent_background": params.get(
                "transparent_background", False
            ),
        }

        return model_input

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
                default_value="1:1",
                label=_("Aspect Ratio"),
                description=_("Aspect ratio of the generated image"),
                choices=[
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
                supported_modes=[ParameterMode.GENERATE],
            ),
            ParameterDefinition(
                name="output_format",
                param_type=ParameterType.CHOICE,
                default_value="jpg",
                label=_("Output Format"),
                description=_(
                    "Format of the output image. Transparent backgrounds "
                    "are always returned as png."
                ),
                choices=["jpg", "png"],
                supported_modes=[ParameterMode.BOTH],
            ),
            ParameterDefinition(
                name="transparent_background",
                param_type=ParameterType.BOOLEAN,
                default_value=False,
                label=_("Transparent Background"),
                description=_(
                    "Generate an image with a transparent background. "
                    "When editing, this removes the background from the "
                    "input image."
                ),
                supported_modes=[ParameterMode.BOTH],
            ),
            ParameterDefinition(
                name="thinking_level",
                param_type=ParameterType.CHOICE,
                default_value="high",
                label=_("Thinking Level"),
                description=_(
                    "How much the model reasons before generating. "
                    "Minimal is faster and works well for drafts."
                ),
                choices=["high", "minimal"],
                supported_modes=[ParameterMode.BOTH],
            ),
        ]


nano_banana_3 = NanoBanana3Model()
register_model(nano_banana_3)
