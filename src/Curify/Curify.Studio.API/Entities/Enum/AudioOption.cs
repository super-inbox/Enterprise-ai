// Curify.Studio.API.Entities.Enum/AudioOption.cs
namespace Curify.Studio.API.Entities.Enum
{
    public enum AudioOption
    {
        /// <summary>
        /// Indicates that voice cloning should be attempted for the output audio,
        /// aiming to preserve the original speaker's voice.
        /// </summary>
        Clone,
        /// <summary>
        /// Indicates that a standard, pre-defined Text-to-Speech voice should be used
        /// for the output audio, without attempting voice cloning.
        /// </summary>
        NoClone
    }
}