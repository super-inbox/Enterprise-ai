using Curify.Studio.API.Entities;
using Curify.Studio.API.Helpers;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.DtoParameters;
using Curify.Studio.API.Models.Videos;
using Microsoft.EntityFrameworkCore;

namespace Curify.Studio.API.Infrastructure.Services
{
    public class VideosRepository(DbContext dbContext)
        : RepositoryBase<Video, string>(dbContext), IVideosRepository
    {
        public async Task<PagedList<VideoDto>> GetAllAsync(
            string userId, VideoResourceParameters parameters)
        {
            ArgumentNullException.ThrowIfNull(parameters);
            var queryExpression = DbContext.Set<Video>()
                .Where(v => v.UserId == userId && !v.IsDeleted)
                .GroupBy(v => v.FamilyId)
                .Select(g => new VideoDto
                {
                    Id = g.First().Id,
                    VideoName = g.First().VideoName,
                    Description = g.First().Description ?? string.Empty,
                    FamilyId = g.Key,
                    CreatedAt = g.First().CreatedAt,
                    Versions = g.Select(v => new VideoVersion
                    {
                        Id = v.Id,
                        Status = v.Status,
                        Language = v.Language
                    }).ToList()
                });

            queryExpression = queryExpression.OrderBy(v => v.CreatedAt);

            return await PagedList<VideoDto>.CreateAsync(queryExpression, parameters.PageNumber, parameters.PageSize);
        }

        public async Task<Video?> GetVideoAsync(string videoId)
        {
            return await DbContext.Set<Video>()
                .Where(v => v.Id == videoId && !v.IsDeleted)
                .FirstOrDefaultAsync();
        }

        public async Task<List<Video>> GetVideosByFamilyIdAsync(string familyId)
        {
            return await DbContext.Set<Video>()
                .Where(v => v.FamilyId == familyId && !v.IsDeleted)
                .ToListAsync();
        }
    }
}
