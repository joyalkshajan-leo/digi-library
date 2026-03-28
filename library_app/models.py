from django.db import models
from datetime import date
import uuid
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True) 
    def __str__(self):
        return self.name
    
class Course(models.Model):
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    def __str__(self):
        return self.name
       
class Student(models.Model):
    full_name = models.CharField(max_length=255)
    student_id = models.CharField(max_length=100, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)  
    semester = models.PositiveIntegerField()
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    image = models.ImageField(upload_to='profile_images/', null=True, blank=True)

    def __str__(self):
        return self.full_name

class Teacher(models.Model):
    name = models.CharField(max_length=255)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    image = models.ImageField(upload_to='teacher_images/', null=True, blank=True)

    def __str__(self):
        return self.name

class Library(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)

    def __str__(self):
        return self.name
    
class Book(models.Model):
    book_name = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    description = models.TextField(blank=True,null=True)
    quantity = models.IntegerField()
    publication_year = models.IntegerField()    
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)    
    image = models.ImageField(upload_to='book_images/', null=True, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateField(auto_now_add=True,blank=True,null=True)

    def __str__(self):
        return self.book_name

    def get_department(self):
        if self.department:
            return self.department.name
        return "General"  
    

class IssuedBook(models.Model):
    books = models.ManyToManyField('Book')
    student = models.ForeignKey('Student', on_delete=models.CASCADE, null=True, blank=True)
    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE, null=True, blank=True)
    issue_date = models.DateField(auto_now_add=True)
    return_date = models.DateField(null=True)
    due_date = models.DateField(null=True)
    is_returned = models.BooleanField(default=False)
    slip_id = models.CharField(max_length=5, unique=True, blank=True, editable=False)

    def save(self, *args, **kwargs):
        if not self.slip_id:
            self.slip_id = uuid.uuid4().hex[:5]  

        super().save(*args, **kwargs)  # Save the IssuedBook first

        if not self.is_returned:  # Only reduce quantity when the book is being issued, not when returned
            for book in self.books.all():
                if book.quantity > 0:  # Make sure there's stock available
                    book.quantity -= 1
                    book.save(update_fields=['quantity', 'is_available'])  # Explicitly update fields

    def __str__(self):
        if self.student:
            book_names = ', '.join([book.book_name for book in self.books.all()])
            return f"Booking by {self.student.full_name} for: {book_names}"
        if self.teacher:
            book_names = ', '.join([book.book_name for book in self.books.all()])
            return f"Booking by {self.teacher.name} for: {book_names}"
        return "Booking by unknown user"

    def is_overdue(self):
        return self.due_date < date.today() and not self.is_returned

class Cart(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, null=True, blank=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, null=True, blank=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.student:
            return f"Cart - {self.student.full_name} - {self.book.book_name}"
        elif self.teacher:
            return f"Cart - {self.teacher.name} - {self.book.book_name}"

    class Meta:
        unique_together = ('student', 'teacher', 'book')  



class Feedback(models.Model): 
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True,)  # This will refer to either Student or Teacher model
    object_id = models.PositiveIntegerField()  # This will store the ID of the related Student or Teacher instance
    content_object = GenericForeignKey('content_type', 'object_id')  # This links to either a Student or Teacher object

    # Feedback details
    name = models.CharField(max_length=30, null=True, blank=True)
    RATING_CHOICES = [ 
        (1, '1'), 
        (2, '2'),  
        (3, '3'), 
        (4, '4'), 
        (5, '5'), 
    ] 
    
    feedback_text = models.TextField()  
    rating = models.IntegerField(choices=RATING_CHOICES)   
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self): 
        return f"Rating: {self.rating}, feedback: {self.feedback_text[:50]}..."



class Student_contact(models.Model):
    student_name = models.CharField(max_length=255)
    email = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.CharField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True,blank=True,null=True)  # Added this line

    def __str__(self): 
        return str(self.student_name)
    
class Teacher_contact(models.Model):
    teacher_name = models.CharField(max_length=255)
    email = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.CharField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True,blank=True,null=True)  # Added this line

    def __str__(self): 
        return str(self.teacher_name)
    
class Library_contact(models.Model):
    library_name = models.CharField(max_length=255)
    email = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.CharField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True,blank=True,null=True)  # Added this line

    def __str__(self): 
        return str(self.library_name)
