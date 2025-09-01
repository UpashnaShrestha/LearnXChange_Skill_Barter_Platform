from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, Skill, Follow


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
