using Curify.Studio.API.Entities;
using Curify.Studio.API.Infrastructure.Services;

namespace Curify.Studio.API.Infrastructure.Repository
{
    public class RepositoryWrapper(
        ApplicationDbContext dbContext)
        : IRepositoryWrapper
    {
        private readonly IVideosRepository? videosRepository;

        private readonly ISubtitleRepository? subtitlesRepository;

        public ApplicationDbContext DbContext { get; } = dbContext;

        public IVideosRepository Videos => this.videosRepository ?? new VideosRepository(DbContext);

        public ISubtitleRepository Subtitles => this.subtitlesRepository ?? new SubtitlesRepository(DbContext);
    }
}
