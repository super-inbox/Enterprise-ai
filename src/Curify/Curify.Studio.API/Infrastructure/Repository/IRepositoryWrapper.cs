using Curify.Studio.API.Infrastructure.Services;

namespace Curify.Studio.API.Infrastructure.Repository
{
    public interface IRepositoryWrapper
    {
        IVideosRepository Videos { get; }

        ISubtitleRepository Subtitles { get; }
    }
}
