using AutoMapper;
using Azure.Storage.Queues;
using Curify.Studio.API.Entities;
using Curify.Studio.API.Helpers;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.Subtitles;
using Microsoft.AspNetCore.Mvc;
using System.Text;
using System.Text.Json;

namespace Curify.Studio.API.Controllers
{
    [Route("api/users/{userId}")]
    [ApiController]
    public class SubtitleController : ControllerBase
    {
        private IRepositoryWrapper RepositoryWrapper { get; }

        private IMapper Mapper { get; }

        //private readonly QueueClient queueClient;
        private readonly FastClient client;

        public SubtitleController(
            IConfiguration configuration,
            IRepositoryWrapper repositoryWrapper,
            FastClient client,
            IMapper mapper)
            //Dictionary<string, QueueClient> queueClients)
        {
            this.RepositoryWrapper = repositoryWrapper;
            this.Mapper = mapper;
            this.client = client;
            //queueClients.TryGetValue("UpdateTranslateQueue", out this.queueClient!);
        }

        [HttpGet("videos/{videoId}/subtitles", Name = nameof(GetSubtitlesByVideoIdAsync))]
        public async Task<IActionResult> GetSubtitlesByVideoIdAsync([FromRoute] string userId, [FromRoute] string videoId)
        {
            var subtitles = await this.RepositoryWrapper.Subtitles.GetSubtitlesByVideoIdAsync(videoId);
            if (subtitles.Count == 0)
            {
                return BadRequest();
            }

            var returnDto = this.Mapper.Map<List<SubtitleDto>>(subtitles);
            return Ok(returnDto);
        }

        [HttpPut("videos/{videoId}/subtitles", Name = nameof(UpdateSubtitlesByVideoIdAsync))]
        public async Task<IActionResult> UpdateSubtitlesByVideoIdAsync(
            [FromRoute] string userId, [FromRoute] string videoId, List<SubtitleUpdateDto> subtitleDto)
        {
            var subtitles = await this.RepositoryWrapper.Subtitles.GetSubtitlesByVideoIdAsync(videoId);
            if (subtitles.Count == 0)
            {
                return BadRequest();
            }

            var subtitlesDict = subtitleDto.ToDictionary(kv => kv.SegmentIndex, kv => kv.Text);
            List<Subtitle> updateSubtitles = new();
            foreach (var subtitle in subtitles)
            {
                if (subtitlesDict.TryGetValue(subtitle.SegmentIndex, out string? value))
                {
                    subtitle.Text = value;
                    this.RepositoryWrapper.Subtitles.Update(subtitle);
                }
            }

            var video = await this.RepositoryWrapper.Videos.GetByIdAsync(videoId);
            video.Status = Entities.Enum.VideoStatus.Translating;
            this.RepositoryWrapper.Videos.Update(video);

            await this.client.PostUpdateTranslateAsync(subtitles);
            await this.RepositoryWrapper.Videos.SaveAsync();
            await this.RepositoryWrapper.Subtitles.SaveAsync();
            return NoContent();
        }
    }
}
