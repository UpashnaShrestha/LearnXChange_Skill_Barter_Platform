from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, Skill, Follow, Conversation, Message, Notification, Match


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name', 'category', 'description']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    skills_to_learn = SkillSerializer(many=True, read_only=True)
    skills_to_teach = SkillSerializer(many=True, read_only=True)
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'bio', 'location', 'profile_picture',
            'skills_to_learn', 'skills_to_teach', 'created_at',
            'followers_count', 'following_count'
        ]
    
    def get_followers_count(self, obj):
        return obj.user.followers.count()
    
    def get_following_count(self, obj):
        return obj.user.following.count()


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    skills_to_learn = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Skill.objects.all(), required=False
    )
    skills_to_teach = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Skill.objects.all(), required=False
    )
    
    class Meta:
        model = UserProfile
        fields = ['bio', 'location', 'profile_picture', 'skills_to_learn', 'skills_to_teach']


class ExploreUserSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    skills_to_learn = SkillSerializer(many=True, read_only=True)
    skills_to_teach = SkillSerializer(many=True, read_only=True)
    matching_skills = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'bio', 'location', 'profile_picture',
            'skills_to_learn', 'skills_to_teach', 'matching_skills', 'is_following'
        ]
    
    def get_matching_skills(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return {'can_teach_to_user': [], 'wants_to_learn_from_user': []}
        
        try:
            current_profile = request.user.userprofile
            user_learning_skills = current_profile.skills_to_learn.all()
            user_teaching_skills = current_profile.skills_to_teach.all()
            
            can_teach_to_user = obj.skills_to_teach.filter(
                id__in=user_learning_skills.values_list('id', flat=True)
            )
            wants_to_learn_from_user = obj.skills_to_learn.filter(
                id__in=user_teaching_skills.values_list('id', flat=True)
            )
            
            return {
                'can_teach_to_user': SkillSerializer(can_teach_to_user, many=True).data,
                'wants_to_learn_from_user': SkillSerializer(wants_to_learn_from_user, many=True).data
            }
        except UserProfile.DoesNotExist:
            return {'can_teach_to_user': [], 'wants_to_learn_from_user': []}
    
    def get_is_following(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        return Follow.objects.filter(
            follower=request.user,
            followed=obj.user
        ).exists()


class FollowSerializer(serializers.ModelSerializer):
    follower = UserSerializer(read_only=True)
    followed = UserSerializer(read_only=True)
    
    class Meta:
        model = Follow
        fields = ['id', 'follower', 'followed', 'created_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    sender_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Message
        fields = ['id', 'conversation', 'sender', 'sender_id', 'content', 'is_read', 'created_at']
        read_only_fields = ['id', 'is_read', 'created_at']
    
    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)


class ConversationSerializer(serializers.ModelSerializer):
    participant1 = UserSerializer(read_only=True)
    participant2 = UserSerializer(read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    other_participant = serializers.SerializerMethodField()
    can_message = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'participant1', 'participant2', 'other_participant',
            'last_message', 'unread_count', 'can_message',
            'created_at', 'updated_at'
        ]
    
    def get_last_message(self, obj):
        last_message = obj.messages.last()
        if last_message:
            return {
                'id': last_message.id,
                'sender': last_message.sender.username,
                'content': last_message.content[:50] + '...' if len(last_message.content) > 50 else last_message.content,
                'created_at': last_message.created_at,
                'is_read': last_message.is_read
            }
        return None
    
    def get_unread_count(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return 0
        
        # Count unread messages not sent by current user
        return obj.messages.filter(is_read=False).exclude(sender=request.user).count()
    
    def get_other_participant(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        
        other_user = obj.get_other_participant(request.user)
        return UserSerializer(other_user).data
    
    def get_can_message(self, obj):
        return obj.can_message()


class ConversationDetailSerializer(serializers.ModelSerializer):
    participant1 = UserSerializer(read_only=True)
    participant2 = UserSerializer(read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    other_participant = serializers.SerializerMethodField()
    can_message = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'participant1', 'participant2', 'other_participant',
            'messages', 'can_message', 'created_at', 'updated_at'
        ]
    
    def get_other_participant(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        
        other_user = obj.get_other_participant(request.user)
        return UserSerializer(other_user).data
    
    def get_can_message(self, obj):
        return obj.can_message()


class NotificationSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'sender', 'notification_type',
            'title', 'message', 'link', 'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'recipient', 'created_at']


class MatchSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    receiver = UserSerializer(read_only=True)
    sender_profile = serializers.SerializerMethodField()
    receiver_profile = serializers.SerializerMethodField()
    
    class Meta:
        model = Match
        fields = [
            'id', 'sender', 'receiver', 'sender_profile', 'receiver_profile',
            'status', 'message', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_sender_profile(self, obj):
        try:
            profile = obj.sender.userprofile
            return {
                'bio': profile.bio,
                'location': profile.location,
                'profile_picture': profile.profile_picture.url if profile.profile_picture else None
            }
        except UserProfile.DoesNotExist:
            return None
    
    def get_receiver_profile(self, obj):
        try:
            profile = obj.receiver.userprofile
            return {
                'bio': profile.bio,
                'location': profile.location,
                'profile_picture': profile.profile_picture.url if profile.profile_picture else None
            }
        except UserProfile.DoesNotExist:
            return None
