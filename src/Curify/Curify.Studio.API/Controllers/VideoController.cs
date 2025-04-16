using AutoMapper;
using Azure.Storage.Blobs;
using Azure.Storage.Queues;
using Curify.Studio.API.Entities;
using Curify.Studio.API.Entities.Enum;
using Curify.Studio.API.Helpers;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.DtoParameters;
using Curify.Studio.API.Models.Videos;
using Microsoft.AspNetCore.Mvc;
using System.Text;
using System.Text.Encodings.Web;
using System.Text.Json;

namespace Curify.Studio.API.Controllers
{
    [Route("api/users/{userId}/videos")]
    [ApiController]
    public class VideoController : ControllerBase
    {
        private IRepositoryWrapper RepositoryWrapper { get; }

        private IMapper Mapper { get; }

        private readonly JsonSerializerOptions jsonSerializerOptions = new()
        {
            Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping
        };

        //private readonly QueueClient queueClient;
        private readonly FastClient client;

        private readonly BlobContainerClient blobContainerClient;

        public VideoController(
            IConfiguration configuration,
            IRepositoryWrapper repositoryWrapper,
            IMapper mapper,
            FastClient client,
            //Dictionary<string, QueueClient> queueClients,
            BlobContainerClient blobContainerClient)
        {
            this.RepositoryWrapper = repositoryWrapper;
            this.Mapper = mapper;
            this.client = client;
            //queueClients.TryGetValue("TranslateQueue", out this.queueClient!);        
            this.blobContainerClient = blobContainerClient;
        }

        [HttpPost("upload")]
        [RequestSizeLimit(500_000_000)]
        public async Task<IActionResult> UploadVideoAsync(
            [FromRoute] string userId, IFormFile file, [FromForm] string language, [FromForm] string? description)
        {
            if (file == null || file.Length == 0)
            {
                return BadRequest("No video file uploaded.");
            }

            if (string.IsNullOrEmpty(language))
            {
                return BadRequest("Missing language params.");
            }


            BlobClient blob = this.blobContainerClient.GetBlobClient($"{DateTimeOffset.UtcNow.ToUnixTimeSeconds()}_{file.FileName}");
            using (var fileStream = file.OpenReadStream())
            {
                await blob.UploadAsync(fileStream);
            }
            
            var video = new Video
            {
                VideoName = file.FileName,
                Description = description,
                FilePath = blob.Name,
                CreatedAt = DateTime.UtcNow,
                IsDeleted = false,
                UserId = userId,
                FamilyId = Guid.NewGuid().ToString(),
                Status = VideoStatus.Uploaded,
                Language = language
            };

            var returnDto = this.Mapper.Map<VideoUploadDto>(video);
            RepositoryWrapper.Videos.Create(video);
            await RepositoryWrapper.Videos.SaveAsync();
            return CreatedAtRoute(
                nameof(GetVideoAsync), new { userId, videoId = video.Id }, returnDto);
        }

        [HttpGet("{videoId}", Name = nameof(GetVideoAsync))]
        public async Task<IActionResult> GetVideoAsync([FromRoute] string userId, [FromRoute] string videoId)
        {
            var video = await this.RepositoryWrapper.Videos.GetVideoAsync(videoId);
            if (video == null || video.UserId != userId)
            {
                return NotFound();
            }

            var returnDto = this.Mapper.Map<VideoDto>(video);
            return Ok(returnDto);
        }

        [HttpGet(Name = nameof(GetVideosAsync))]
        public async Task<ActionResult<IEnumerable<VideoDto>>> GetVideosAsync(
            [FromRoute] string userId, [FromQuery] VideoResourceParameters parameters)
        {
            var videoDtos = await this.RepositoryWrapper.Videos.GetAllAsync(userId, parameters);
            var previousPageLink = videoDtos.HasPrevious ?
                CreateVideosResourceUri(parameters, ResourceUriType.PreviousPage) : null;
            var nextPageLink = videoDtos.HasNext ?
                CreateVideosResourceUri(parameters, ResourceUriType.NextPage) : null;
            var paginationMetadata = new
            {
                totalCount = videoDtos.TotalCount,
                pageSize = videoDtos.PageSize,
                currentPage = videoDtos.CurrentPage,
                totalPages = videoDtos.TotalPages,
                previousPageLink,
                nextPageLink
            };

            Response.Headers.Append("X-Pagination", JsonSerializer.Serialize(
                paginationMetadata, this.jsonSerializerOptions));
            return Ok(videoDtos);
        }

        [HttpPost("{videoId}/language/{language}")]
        public async Task<IActionResult> VideoTranslationAsync(
            [FromRoute] string userId, [FromRoute] string videoId, [FromRoute] string language, [FromForm] bool voiceover=false)
        {
            var video = await this.RepositoryWrapper.Videos.GetVideoAsync(videoId);
            if (video == null || video.UserId != userId)
            {
                return NotFound();
            }

            var videos = await this.RepositoryWrapper.Videos.GetVideosByFamilyIdAsync(video.FamilyId);
            var targetVideo = videos.FirstOrDefault(v => v.Language == language);
            VideoUploadDto returnDto = new();
            if (targetVideo == null)
            {
                targetVideo = new Video
                {
                    Id = Guid.NewGuid().ToString(),
                    VideoName = video.VideoName,
                    Description = video.Description,
                    FilePath = string.Empty,
                    CreatedAt = DateTime.UtcNow,
                    IsDeleted = false,
                    UserId = userId,
                    FamilyId = video.FamilyId,
                    Status = VideoStatus.Processing,
                    Language = language
                };

                returnDto = this.Mapper.Map<VideoUploadDto>(targetVideo);
                RepositoryWrapper.Videos.Create(targetVideo);
            }
            else
            {
                targetVideo.FilePath = string.Empty;
                targetVideo.UpdatedAt = DateTime.UtcNow;
                targetVideo.Status = VideoStatus.Processing;
                returnDto = this.Mapper.Map<VideoUploadDto>(targetVideo);
                RepositoryWrapper.Videos.Update(targetVideo);
            }

            var messagePayload = new VideoQueueMessage
            {
                SourceId = video.Id,
                FileName = video.VideoName,
                FamilyId = video.FamilyId,
                SourceFilePath = video.FilePath,
                SourceLanguage = video.Language,
                TargetId = targetVideo.Id,
                IsVoiceConvert = voiceover,
                TargetLanguage = language
            };

            await this.client.PostTranslateAsync(messagePayload);
            await RepositoryWrapper.Videos.SaveAsync();
            return CreatedAtRoute(
                nameof(GetVideoAsync), new { userId, videoId = video.Id }, returnDto);
        }

        [HttpDelete("{videoId}")]
        public async Task<IActionResult> DeleteVideo([FromRoute] string userId, [FromRoute] string videoId)
        {
            var video = await this.RepositoryWrapper.Videos.GetVideoAsync(videoId);

            if (video == null || video.UserId != userId)
            {
                return NotFound("Video not found.");
            }

            video.IsDeleted = true;
            video.UpdatedAt = DateTime.UtcNow;
            this.RepositoryWrapper.Videos.Update(video);
            await RepositoryWrapper.Videos.SaveAsync();
            return NoContent();
        }

        [HttpPut("{videoId}")]
        public async Task<ActionResult<VideoDto>> UpdateVideoAsync(
            [FromRoute] string userId, [FromRoute] string videoId, VideoUpdateDto videoDto)
        {
            var video = await RepositoryWrapper.Videos.GetVideoAsync(videoId);
            if (video == null || video.UserId != userId)
            {
                return NotFound("Video not found.");
            }

            this.Mapper.Map(videoDto, video);
            RepositoryWrapper.Videos.Update(video);
            await RepositoryWrapper.Videos.SaveAsync();
            return NoContent();
        }

        [HttpGet("{videoId}/download")]
        public async Task<IActionResult> DownloadVideoAsync([FromRoute] string userId, [FromRoute] string videoId)
        {
            var video = await this.RepositoryWrapper.Videos.GetVideoAsync(videoId);
            if (video == null || video.UserId != userId)
            {
                return NotFound();
            }

            BlobClient blob = this.blobContainerClient.GetBlobClient(video.FilePath);
            if (!await blob.ExistsAsync())
            {
                return NotFound();
            }

            var file = await blob.DownloadStreamingAsync();
            return File(file.Value.Content, "application/octet-stream", video.VideoName);
        }

        private string? CreateVideosResourceUri(VideoResourceParameters parameters, ResourceUriType type)
        {
            return type switch
            {
                ResourceUriType.PreviousPage => Url.Link(nameof(GetVideosAsync), new
                {
                    pageNumber = parameters.PageNumber - 1,
                    pageSize = parameters.PageSize
                }),
                ResourceUriType.NextPage => Url.Link(nameof(GetVideosAsync), new
                {
                    pageNumber = parameters.PageNumber + 1,
                    pageSize = parameters.PageSize
                }),
                _ => Url.Link(nameof(GetVideosAsync), new
                {
                    pageNumber = parameters.PageNumber,
                    pageSize = parameters.PageSize
                }),
            };
        }
    }
}
