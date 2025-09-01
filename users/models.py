from django.db import models
from django.contrib.auth.models import User


class Skill(models.Model):
    """Model to represent different skills available in the system"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['category', 'name']


class UserProfile(models.Model):
    """Extended user profile with skill preferences"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    profile_picture = models.URLField(blank=True)
    
    # Skills the user wants to learn
    skills_to_learn = models.ManyToManyField(
        Skill, 
        related_name='learners',
        blank=True
    )
    
    # Skills the user can teach
    skills_to_teach = models.ManyToManyField(
        Skill, 
        related_name='teachers',
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_matching_users(self):
        """Find users whose teaching skills match this user's learning skills
        and whose learning skills match this user's teaching skills"""
        from django.db.models import Q
        
        # Get skills this user wants to learn
        learn_skills = self.skills_to_learn.all()
        # Get skills this user can teach
        teach_skills = self.skills_to_teach.all()
        
        if not learn_skills.exists() and not teach_skills.exists():
            return UserProfile.objects.none()
        
        # Find users who can teach what this user wants to learn
        # AND want to learn what this user can teach
        matching_users = UserProfile.objects.filter(
            Q(skills_to_teach__in=learn_skills) |  # They teach what I want to learn
            Q(skills_to_learn__in=teach_skills)    # They want to learn what I teach
        ).exclude(
            user=self.user  # Exclude current user
        ).distinct()
        
        return matching_users


class Follow(models.Model):
    """Model to handle user following relationships"""
    follower = models.ForeignKey(
        User, 
        related_name='following', 
        on_delete=models.CASCADE
    )
    followed = models.ForeignKey(
        User, 
        related_name='followers', 
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('follower', 'followed')
        
    def __str__(self):
        return f"{self.follower.username} follows {self.followed.username}"
