from django.contrib import admin
from .models import Department, Student , Course , Teacher,Book,Cart,IssuedBook,Feedback,Student_contact,Teacher_contact,Library_contact

admin.site.register(Department)
admin.site.register(Student)
admin.site.register(Course)
admin.site.register(Teacher)
admin.site.register(Book)
admin.site.register(Cart)
admin.site.register(IssuedBook)
admin.site.register(Feedback)
admin.site.register(Student_contact)
admin.site.register(Teacher_contact)
admin.site.register(Library_contact)