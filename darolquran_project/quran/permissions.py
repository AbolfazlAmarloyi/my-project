# darolquran_project/quran/permissions.py

# This is the line that was missing!
from rest_framework import permissions

class IsTeacherOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow teachers to edit objects.
    Students can only view.
    """
    def has_permission(self, request, view):
        # Allow all GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the teachers.
        return request.user.is_authenticated and request.user.role == 'teacher'

class IsStudent(permissions.BasePermission):
    """
    Custom permission to only allow students to access certain views.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'student'

class IsTeacher(permissions.BasePermission):
    """
    Custom permission to only allow users with the 'teacher' role.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'teacher'