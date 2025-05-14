using AutoMapper;
using Curify.Studio.API.Entities;       // Your Entity classes
using Curify.Studio.API.Models.Auth;    // Your Auth DTOs
using Curify.Studio.API.Models.User;    // Your User Profile DTOs
using Curify.Studio.API.Models.User.Credits; // Your Credit DTOs
using Curify.Studio.API.Models.Videos;  // Your Video DTOs

namespace Curify.Studio.API.Profiles
{
    /// <summary>
    /// AutoMapper profile for defining mappings between entities and DTOs.
    /// </summary>
    public class MappingProfile : Profile
    {
        public MappingProfile()
        {
            // --- User Mappings ---
            CreateMap<User, AuthResponse>();
            CreateMap<User, UserProfileDto>();
            CreateMap<RegisterRequest, User>()
                .ForMember(dest => dest.CreatedAt, opt => opt.Ignore()) // Set in application logic
                .ForMember(dest => dest.UpdatedAt, opt => opt.Ignore()) // Set in application logic
                .ForMember(dest => dest.UserId, opt => opt.Ignore())     // Database generated
                .ForMember(dest => dest.PasswordHash, opt => opt.Ignore()) // Hashed in application logic
                .ForMember(dest => dest.GoogleId, opt => opt.Ignore())  // Not from registration
                .ForMember(dest => dest.AccountType, opt => opt.Ignore()) // Set in application logic
                .ForMember(dest => dest.CurrentCredits, opt => opt.Ignore()) // Set in application logic
                .ForMember(dest => dest.SubscriptionId, opt => opt.Ignore()) // Not from registration
                .ForMember(dest => dest.Subscription, opt => opt.Ignore()) // Navigation property
                .ForMember(dest => dest.Videos, opt => opt.Ignore())     // Navigation property
                .ForMember(dest => dest.Transactions, opt => opt.Ignore()); // Navigation property

            CreateMap<UpdateUserProfileRequest, User>()
                 .ForMember(dest => dest.UpdatedAt, opt => opt.MapFrom(src => DateTime.UtcNow)) // Update timestamp on mapping
                 .ForMember(dest => dest.UserId, opt => opt.Ignore()) // Don't map ID from request
                 .ForMember(dest => dest.Email, opt => opt.Ignore()) // Email usually not updated this way
                 .ForMember(dest => dest.PasswordHash, opt => opt.Ignore()) // Password not updated this way
                 .ForMember(dest => dest.GoogleId, opt => opt.Ignore())
                 .ForMember(dest => dest.AccountType, opt => opt.Ignore())
                 .ForMember(dest => dest.CurrentCredits, opt => opt.Ignore())
                 .ForMember(dest => dest.SubscriptionId, opt => opt.Ignore())
                 .ForMember(dest => dest.Subscription, opt => opt.Ignore())
                 .ForMember(dest => dest.Videos, opt => opt.Ignore())
                 .ForMember(dest => dest.Transactions, opt => opt.Ignore());


            // RechargeRequest to Transaction (Example - adjust based on your transaction entity needs)
            CreateMap<RechargeRequest, Transaction>()
                .ForMember(dest => dest.TransactionId, opt => opt.Ignore()) // Database generated
                .ForMember(dest => dest.UserId, opt => opt.Ignore())      // Set in application logic
                .ForMember(dest => dest.TransactionType, opt => opt.MapFrom(src => Entities.Enums.TransactionType.CreditPurchase)) // Set transaction type
                .ForMember(dest => dest.TransactionDate, opt => opt.MapFrom(src => DateTime.UtcNow)) // Set timestamp
                .ForMember(dest => dest.Description, opt => opt.MapFrom(src => $"Credit Recharge - {src.Amount} {src.Currency}")) // Example description
                .ForMember(dest => dest.VideoId, opt => opt.Ignore())     // Not related to a video
                .ForMember(dest => dest.User, opt => opt.Ignore())        // Navigation property
                .ForMember(dest => dest.Video, opt => opt.Ignore())       // Navigation property
                .ForMember(dest => dest.CreatedAt, opt => opt.Ignore()) // Set in application logic
                .ForMember(dest => dest.UpdatedAt, opt => opt.Ignore()); // Set in application logic


            // --- Video Mappings ---
            CreateMap<Video, VideoUploadDto>();

            // Mapping for Video and its lines (nested mapping)
            CreateMap<Video, VideoDto>()
                 .ForMember(dest => dest.Lines, opt => opt.MapFrom(src => src.VideoLines)); // Map the collection of VideoLine to List<VideoLineDto>


            CreateMap<VideoLine, VideoLineDto>();

            // Note: LineUpdateDto is typically used for updating an existing entity, not creating a new one via mapping.
            // The update logic is usually handled manually in the controller or service layer.
            // CreateMap<LineUpdateDto, VideoLine>(); // Not recommended for partial updates like this

            // Mapping from VideoTranslationRequest DTO to the Queue Message DTO
            CreateMap<VideoTranslationRequest, VideoQueueMessage>()
                // You'll need to map properties from the Video entity and other sources in the controller
                // This mapping primarily transfers the request parameters to the message payload structure.
                 .ForMember(dest => dest.SourceVideoId, opt => opt.Ignore()) // Set in controller
                 .ForMember(dest => dest.TargetVideoId, opt => opt.Ignore()) // Set in controller
                 .ForMember(dest => dest.SourceFilePath, opt => opt.Ignore()) // Set in controller
                 .ForMember(dest => dest.SourceLanguage, opt => opt.Ignore()) // Set in controller
                 .ForMember(dest => dest.JobType, opt => opt.Ignore()) // Set in controller (e.g., "InitialTranslation")
                 .ForMember(dest => dest.AudioOption, opt => opt.MapFrom(src => src.AudioOption)) // Map enum
                 .ForMember(dest => dest.SpeakerCount, opt => opt.MapFrom(src => src.SpeakerCount))
                 .ForMember(dest => dest.SubtitlesEnabled, opt => opt.MapFrom(src => src.SubtitlesEnabled))
                 .ForMember(dest => dest.TargetLanguage, opt => opt.MapFrom(src => src.TargetLanguage)); // Map target language


            // Add mappings for other entities and DTOs as you create them
            // CreateMap<SubscriptionPlan, SubscriptionPlanDto>();
            // CreateMap<Subscription, SubscriptionDto>();
            // CreateMap<Transaction, TransactionDto>(); // If you have a DTO for viewing transactions
        }
    }
}