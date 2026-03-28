from django.shortcuts import render, redirect, get_object_or_404,HttpResponse
from .models import Department, Course , Student , Teacher,Teacher_contact , Library , Book,Cart,IssuedBook,Feedback,Student_contact,Library_contact
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.core.files.storage import FileSystemStorage
from django.contrib import messages
from django.contrib.contenttypes.models import ContentType
from datetime import date, timedelta
from datetime import datetime
from datetime import date
import json

 

def main(request):
    new_books = Book.objects.order_by('-created_at')[:8]  
    return render(request,'main.html', {'new_books': new_books})

# ......................Student........................


def index(request):
    new_books = Book.objects.order_by('-created_at')[:8]  
    return render(request, 'index.html', {'new_books': new_books})

def student_register(request):
    departments = Department.objects.all()
    courses = Course.objects.all()
    courses_json = json.dumps([
        {
            'id': course.id,
            'name': course.name,
            'department_id': course.department.id
        }
        for course in courses
    ])
    if request.method == "POST":
        name = request.POST.get('full_name')
        stid = request.POST.get('student_id')
        department_id = request.POST.get('department')  
        course_id = request.POST.get('course')  
        semester = request.POST.get('semester')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        password = request.POST.get('password')
        image = request.FILES.get('image')  
        department = Department.objects.get(id=department_id)  
        course = Course.objects.get(id=course_id) 
        
        if Student.objects.filter(student_id=stid).exists():
            alert = "<script>alert('Register No already exists');window.location.href='/student_register/';</script>"
            return HttpResponse(alert)
        
        if Student.objects.filter(email=email).exists():
            alert = "<script>alert('Email already exists');window.location.href='/student_register/';</script>"
            return HttpResponse(alert)

        obj = Student(
            full_name=name,
            student_id=stid,
            department=department, 
            course=course, 
            semester=semester,
            phone=phone,
            email=email,
            password=password,
            image=image
        )
        obj.save()
        alert = "<script>alert('Registration Successful');window.location.href='/student_login/';</script>"
        return HttpResponse(alert)
    context = {
        'departments': departments,
        'courses_json': courses_json,  
    }
    return render(request, 'student_register.html', context)


def student_login(request):
    msg=None
    if request.method == "POST":
        student_id = request.POST.get('student_id')
        password = request.POST.get('password')
        try:
            us = Student.objects.get(student_id=student_id,password=password)
            request.session['email'] = us.email
            request.session['student_id'] = us.id 
            alert = "<script>alert('Login Successful');window.location.href='/index/';</script>"
            return HttpResponse(alert) 
        except Student.DoesNotExist:
            msg = "Invalid Student ID or password"
    return render(request,'student_login.html', {'msg': msg})





def student_profile(request):
    semail = request.session.get('email')  
    print(f"Logged-in student email: {semail}")  
    if not semail:
        return redirect('student_login')  
    try:
        student = Student.objects.get(email=semail)
    except Student.DoesNotExist:
        print(f"No student found with email: {semail}")  
        return redirect('student_login') 
    if request.method == 'POST':
        student.full_name = request.POST.get('username')
        student.student_id = request.POST.get('student_id')
        student.semester = request.POST.get('semester')
        student.phone = request.POST.get('phnumber')
        student.email = request.POST.get('email')
        if request.FILES.get('profile_image'):
            student.image = request.FILES['profile_image']
        student.save()  
        return redirect('student_profile')  
    return render(request, 'studentprofile.html', {'student': student})

def student_logout(request):
    if 'email' in request.session:
        del request.session['email']
    return redirect('main')  

from django.db.models import Q

def student_book_view(request):
    departments = Department.objects.all()
    books = Book.objects.all()

    # Filter by book name if provided
    if 'book_name' in request.GET and request.GET['book_name']:
        books = books.filter(book_name__icontains=request.GET['book_name'])

    # Filter by author if provided
    if 'author' in request.GET and request.GET['author']:
        books = books.filter(author__icontains=request.GET['author'])

    # Filter by department if provided
    if 'department' in request.GET and request.GET['department']:
        books = books.filter(department__name=request.GET['department'])

    return render(request, 'sbook_view.html', {
        'books': books,
        'departments': departments,
        'request': request
    })



def book_cart(request):
    student_id = request.session.get('student_id')
    
    if not student_id:
        messages.error(request, "You must be logged in to view your cart.")
        return redirect('student_login') 
    
    try:
        cart_items = Cart.objects.filter(student_id=student_id)

        if not cart_items:
            messages.info(request, "Your cart is empty.")
    except Cart.DoesNotExist:
        cart_items = []
        messages.error(request, "Error retrieving your cart.")

    return render(request, 'bookcart.html', {'cart_items': cart_items})

def remove_from_cart(request, cart_item_id):
    semail = request.session.get('email')
    
    if not semail:
        return redirect('login') 
    
    try:
        cart_item = Cart.objects.get(id=cart_item_id, student__email=semail)
        
        cart_item.delete()
        
        messages.success(request, "Item removed from your cart.")
    except Cart.DoesNotExist:
        messages.error(request, "Item not found in your cart.")
    
    return redirect('book_cart')  

def add_to_cart(request, book_id):
    student_id = request.session.get('student_id')
    if not student_id:
        messages.error(request, "You must be logged in to add books to your cart.")
        return redirect('student_login') 

    try:
        book = Book.objects.get(id=book_id)

        student = Student.objects.get(id=student_id)

        if book.is_available and book.quantity > 0:
            cart_item, created = Cart.objects.get_or_create(student=student, book=book)

            if created:
                messages.success(request, f'{book.book_name} has been added to your cart.')
            else:
                messages.info(request, f'{book.book_name} is already in your cart.')

        else:
            messages.error(request, f'{book.book_name} is not available right now.')

    except Book.DoesNotExist:
        messages.error(request, "The book does not exist.")
    except Student.DoesNotExist:
        messages.error(request, "Student session is invalid.")

    return redirect('student_book_view')  

from datetime import date, timedelta
from django.contrib import messages
from django.shortcuts import redirect

def make_booking(request):
    if request.method == 'POST':
        cart_item_ids = request.POST.getlist('cart_item_ids')  
        return_date = request.POST.get('return_date')  

        # Check if return date is provided
        if not return_date:
            messages.error(request, "Return date is required.")
            return redirect('book_cart') 

        try:
            # Convert return date from string to date object
            return_date = date.fromisoformat(return_date)
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect('book_cart') 

        # Ensure return date is not in the past
        if return_date < date.today():
            messages.error(request, "Return date cannot be in the past.")
            return redirect('book_cart')

        # Ensure return date does not exceed 30 days from today
        if return_date > date.today() + timedelta(days=30):
            messages.error(request, "Return date cannot exceed 30 days from today.")
            return redirect('book_cart')

        student_email = request.session.get('email')
        if not student_email:
            messages.error(request, "You must be logged in to make a booking.")
            return redirect('login') 

        cart_items = Cart.objects.filter(id__in=cart_item_ids, student__email=student_email)

        if not cart_items.exists():
            messages.error(request, "Some of the selected books are no longer available in the cart.")
            return redirect('book_cart')  

        # Create IssuedBook instance
        issued_book = IssuedBook.objects.create(
            student=cart_items[0].student,  
            return_date=return_date, 
            due_date=return_date,  
            is_returned=False
        )

        issued_book.books.set([cart_item.book for cart_item in cart_items])

        # Update book quantities outside the IssuedBook save method
        for cart_item in cart_items:
            book = cart_item.book  
            if book.quantity > 0:
                book.quantity -= 1  
                if book.quantity == 0:
                    book.is_available = False
                book.save(update_fields=['quantity', 'is_available'])  # Explicitly update fields

        cart_items.delete()

        messages.success(request, "Your books have been successfully booked.")
        return redirect('book_cart')

def order_history(request):
    student_email = request.session.get('email')

    if not student_email:
        messages.error(request, "You must be logged in to view your order history.")
        return redirect('student_login')  

    try:
        student = Student.objects.get(email=student_email)

        issued_books = IssuedBook.objects.filter(student=student).order_by('-issue_date')

        return render(request, 'order_history.html', {'issued_books': issued_books})
    
    except Student.DoesNotExist:
        messages.error(request, "Student not found.")
        return redirect('student_login')

def student_feedback(request):
    semail = request.session.get('email') 
    if not semail:
        return redirect('login')
    
    user = get_object_or_404(Student, email=semail)
    
    if request.method == 'POST': 
        feedback_text = request.POST.get('feedback_text')
        rating = request.POST.get('rating')
        
        content_type = ContentType.objects.get_for_model(Student)
        
        Feedback.objects.create(
            content_type=content_type,  
            object_id=user.id,  
            name=user.full_name, 
            feedback_text=feedback_text,
            rating=rating,
        )
        
        return redirect('feedback_success')  
    
    return render(request, 'feedback.html', {'user': user})

def feedback_success(request):
    return render(request,'f_success.html')

def st_contact(request):
    m = request.session.get('email')
    con = Student.objects.get(email=m)  
    
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')        
        obj = Student_contact(student_name=name, email=email, subject=subject, message=message)
        obj.save()     
        alert="<script>alert('Thank you for your response');window.location.href='/index/';</script>" 
        return HttpResponse(alert)     
    

    return render(request, 'scontact.html', {'con': con})















# ......................Teacher........................



def teacher_home(request):
    new_books = Book.objects.order_by('-created_at')[:8]  
    return render(request, 'teacher_home.html', {'new_books': new_books})

def teacher_register(request):
    departments = Department.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        department_id = request.POST.get('department')  
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        password = request.POST.get('password')
        image = request.FILES.get('image')

        department = Department.objects.get(id=department_id)
        if Teacher.objects.filter(email=email).exists():
            alert = "<script>alert('Email already exists');window.location.href='/teacher_register/';</script>"
            return HttpResponse(alert)

        teacher = Teacher(
            name=name,
            department=department,
            phone=phone,
            email=email,
            password=password,
            image=image
        )
        teacher.save()
        alert = "<script>alert('Registration Successful');window.location.href='/teacher_login/';</script>"
        return HttpResponse(alert)

    context = {
        'departments': departments,  
    }
    
    return render(request, 'treg.html', context)

def teacher_login(request):
    msg=None
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            teacher = Teacher.objects.get(email=email, password=password)
            
            request.session['email'] = teacher.email
            request.session['teacher_id'] = teacher.id
            alert = "<script>alert('Login Successful');window.location.href='/teacher_home/';</script>"
            return HttpResponse(alert)
        
        except Teacher.DoesNotExist:
            msg = "Invalid email or password"
    return render(request, 'tlog.html',{'msg': msg})

def teacher_profile(request):
    email = request.session.get('email')  

    if not email:
        return redirect('teacher_login')  
    
    try:
        teacher = Teacher.objects.get(email=email) 
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher not found")
        return redirect('teacher_login')  
    
    if request.method == 'POST':
        teacher.name = request.POST.get('username')
        teacher.phone = request.POST.get('phnumber')
        teacher.email = request.POST.get('email')
        if request.FILES.get('profile_image'):
            teacher.image = request.FILES['profile_image']
        teacher.save()  
        
        return redirect('teacher_profile') 
    
    context = {
        'teacher': teacher, 
    }
    
    return render(request, 'teacher_profile.html', context)  

def teacher_logout(request):
    if 'email' in request.session:
        del request.session['email']
    if 'teacher_id' in request.session:
        del request.session['teacher_id']
    return redirect('main')

def teacher_book_view(request):
    # Get all departments to display in the department filter
    departments = Department.objects.all()

    # Get all books initially
    books = Book.objects.all()

    # Apply filters based on the GET parameters
    if 'book_name' in request.GET and request.GET['book_name']:
        books = books.filter(book_name__icontains=request.GET['book_name'])
    
    if 'author' in request.GET and request.GET['author']:
        books = books.filter(author__icontains=request.GET['author'])
    
    if 'department' in request.GET and request.GET['department']:
        books = books.filter(department__name=request.GET['department'])

    # Render the filtered books along with department options and current search state
    return render(request, 'tbooks.html', {
        'books': books,
        'departments': departments,  
        'request': request
    })

def teacher_cart(request):
    teacher_id = request.session.get('teacher_id')
    
    if not teacher_id:
        messages.error(request, "You must be logged in to view your cart.")
        return redirect('teacher_login')  
    
    cart_items = Cart.objects.filter(teacher_id=teacher_id)

    if not cart_items:
        messages.info(request, "Your cart is empty.")

    return render(request, 'tcart.html', {'cart_items': cart_items})

def tremove_from_cart(request, cart_item_id):
    teacher_id = request.session.get('teacher_id')
    
    if not teacher_id:
        return redirect('teacher_login') 
    
    try:
        cart_item = Cart.objects.get(id=cart_item_id, teacher_id=teacher_id)
        cart_item.delete()
        messages.success(request, "Item removed from your cart.")
    except Cart.DoesNotExist:
        messages.error(request, "Item not found in your cart.")
    
    return redirect('teacher_cart')

def tadd_to_cart(request, book_id):
    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        messages.error(request, "You must be logged in to add books to your cart.")
        return redirect('teacher_login')
    
    try:
        book = Book.objects.get(id=book_id)
        teacher = Teacher.objects.get(id=teacher_id)
        cart_item, created = Cart.objects.get_or_create(teacher=teacher, book=book)

        if created:
            messages.success(request, f'{book.book_name} has been added to your cart.')
        else:
            messages.info(request, f'{book.book_name} is already in your cart.')

    except Book.DoesNotExist:
        messages.error(request, "The book does not exist.")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher session is invalid.")

    return redirect('teacher_book_view')

from datetime import date, timedelta
from django.contrib import messages
from django.shortcuts import redirect

def make_booking_teacher(request):
    if request.method == 'POST':
        cart_item_ids = request.POST.getlist('cart_item_ids')
        return_date = request.POST.get('return_date')

        if not return_date:
            messages.error(request, "Return date is required.")
            return redirect('teacher_cart')

        try:
            # Convert return date from string to date object
            return_date = date.fromisoformat(return_date)
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect('teacher_cart')

        # Ensure return date is not in the past
        if return_date < date.today():
            messages.error(request, "Return date cannot be in the past.")
            return redirect('teacher_cart')

        # Ensure return date does not exceed 30 days from today
        if return_date > date.today() + timedelta(days=30):
            messages.error(request, "Return date cannot exceed 30 days from today.")
            return redirect('teacher_cart')

        teacher_email = request.session.get('email')
        if not teacher_email:
            messages.error(request, "You must be logged in to make a booking.")
            return redirect('teacher_login')

        # Get the teacher based on the session email
        teacher = Teacher.objects.filter(email=teacher_email).first()  # Assuming you have a Teacher model
        if not teacher:
            messages.error(request, "Teacher not found.")
            return redirect('teacher_login')

        cart_items = Cart.objects.filter(id__in=cart_item_ids, teacher=teacher)

        if not cart_items.exists():
            messages.error(request, "Some of the selected books are no longer available in the cart.")
            return redirect('teacher_cart')

        # Create an IssuedBook instance with the teacher
        issued_book = IssuedBook.objects.create(
            teacher=teacher,
            return_date=return_date,
            due_date=return_date,
            is_returned=False
        )

        # Set the books related to the issued book
        issued_book.books.set([cart_item.book for cart_item in cart_items])

        # Update book quantities and availability
        for cart_item in cart_items:
            book = cart_item.book
            if book.quantity > 0:
                book.quantity -= 1
                if book.quantity == 0:
                    book.is_available = False
                book.save()

        # Delete cart items after the booking
        cart_items.delete()

        messages.success(request, "Your books have been successfully booked.")
        return redirect('teacher_cart')

    else:
        teacher_email = request.session.get('email')
        if not teacher_email:
            messages.error(request, "You must be logged in to view your cart.")
            return redirect('teacher_login')

        cart_items = Cart.objects.filter(teacher__email=teacher_email)
        return render(request, 'tcart.html', {'cart_items': cart_items})

def teacher_order_history(request):
    teacher_email = request.session.get('email')

    if not teacher_email:
        messages.error(request, "You must be logged in to view your order history.")
        return redirect('teacher_login')

    try:
        teacher = Teacher.objects.get(email=teacher_email)  # Fetch teacher instead of student

        # Fetch issued books for the teacher
        issued_books = IssuedBook.objects.filter(teacher=teacher).order_by('-issue_date')

        return render(request, 'torderhistory.html', {'issued_books': issued_books})

    except Teacher.DoesNotExist:
        messages.error(request, "Teacher not found.")
        return redirect('teacher_login')

def teacher_feedback(request):
    semail = request.session.get('email')  
    
    if not semail:
        return redirect('teacher_login')  
    
    user = get_object_or_404(Teacher, email=semail)
    
    if request.method == 'POST':
        feedback_text = request.POST.get('feedback_text')  
        rating = request.POST.get('rating')  
        
        teacher = get_object_or_404(Teacher, email=semail)  

        Feedback.objects.create(
            content_type=ContentType.objects.get_for_model(Teacher),  
            object_id=teacher.id,  
            name=user.name,  
            feedback_text=feedback_text,
            rating=rating,  
        )
        return redirect('tfeedback_success') 
    
    return render(request, 'teachfeedback.html', {'user': user})

def tfeedback_success(request):
    return render(request, 'tf_success.html')

def tc_contact(request):
    m = request.session.get('email')
    con = Teacher.objects.get(email=m)  
    
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')        
        obj = Teacher_contact(teacher_name=name, email=email, subject=subject, message=message)
        obj.save()    
        alert="<script>alert('Thank you for your response');window.location.href='/teacher_home/';</script>" 
        return HttpResponse(alert)   
    else:
        message = None

    return render(request, 'tcontact.html', {'con': con, 'message': message})









# ......................Library........................




def library_home(request):
    return render(request,'lib_home.html')

def library_register(request):

    if request.method == "POST":
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if Library.objects.filter(email=email).exists():
            alert = "<script>alert('Email already exists');window.location.href='/library_register/';</script>"
            return HttpResponse(alert)            
        library = Library(
            name=name,
            phone=phone,
            email=email,
            password=password, 
        )
        library.save()
        alert = "<script>alert('Registration Successful');window.location.href='/library_login/';</script>"
        return HttpResponse(alert)
    
    return render(request, 'libreg.html')

def library_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            library = Library.objects.get(email=email, password=password)

            request.session['email'] = library.email
            request.session['library_id'] = library.id
            alert = "<script>alert('Login Successful');window.location.href='/library_home/';</script>"
            return HttpResponse(alert)

        except Library.DoesNotExist:
            messages.error(request, "Invalid email or password")      
        return render(request, 'liblog.html', {'msg': messages.get_messages(request)})

    return render(request, 'liblog.html')

def manage_books(request):
    return render(request,'manage_books.html')

def add_books(request):
    if request.method == 'POST':
        book_name = request.POST.get('book_name')
        author = request.POST.get('author')
        description = request.POST.get('description')
        quantity = request.POST.get('quantity')
        publication_year = request.POST.get('publication_year')
        department_id = request.POST.get('department')  
        image = request.FILES.get('image') 
        is_available = 'is_available' in request.POST  

        if department_id:
            try:
                department = Department.objects.get(id=department_id)
            except Department.DoesNotExist:
                department, created = Department.objects.get_or_create(name="General")
        else:
            department, created = Department.objects.get_or_create(name="General")

        new_book = Book(
            book_name=book_name,
            author=author,
            description=description,
            quantity=quantity,
            publication_year=publication_year,
            department=department,
            image=image,
            is_available=is_available
        )
        new_book.save()      
        return redirect('manage_books') 
    departments = Department.objects.all()

    return render(request, 'addbooks.html', {'departments': departments})

def books_list(request):
    # Get the list of all departments
    departments = Department.objects.all()
    
    # Get the selected department from the query string
    selected_department = request.GET.get('department', None)
    
    # If a department is selected, filter books by that department
    if selected_department:
        books = Book.objects.filter(department__name=selected_department)
    else:
        books = Book.objects.all()
    
    total_books = books.count()
    
    return render(request, 'booklist.html', {
        'books': books,
        'total_books': total_books,
        'departments': departments,
        'selected_department': selected_department
    })

def edit_book(request):
    if request.method == 'POST':
        book_id = request.POST['book_id']  
        book = get_object_or_404(Book, id=book_id)        
        book.book_name = request.POST['book_name']
        book.author = request.POST['author']
        book.quantity = request.POST['quantity']        
        department_id = request.POST['department']
        if department_id:
            book.department = get_object_or_404(Department, id=department_id)
        else:
            book.department = None         
        book.is_available = request.POST['is_available'] == 'True'       
        book.save()        
        return redirect('books_list')
    return redirect('books_list')

def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    return redirect('books_list')

def booked_details(request):
    today = date.today()  # Get today's date
    soon_due_date = today + timedelta(days=7)  # Date 7 days from today

    search_query = request.GET.get('search_query', '').strip()
    if search_query:
        issued_books = IssuedBook.objects.filter(
            slip_id__icontains=search_query
        ) | IssuedBook.objects.filter(
            student__full_name__icontains=search_query
        ) | IssuedBook.objects.filter(
            teacher__name__icontains=search_query
        )
    else:
        issued_books = IssuedBook.objects.all().order_by('-issue_date')  # Order by issue date

    return render(request, 'booked_details.html', {
        'issued_books': issued_books,
        'today': today,
        'soon_due_date': soon_due_date,
    })

def mark_book_returned(request, issued_book_id):
    if request.method == 'POST':
        issued_book = IssuedBook.objects.get(id=issued_book_id)
    
        # Mark the book as returned
        issued_book.is_returned = True

        # Update the quantity of each book in the Book model
        for book in issued_book.books.all():
            # Increase the quantity of the book by 1 as it is returned

            book.quantity += 1
            book.is_available = True
            book.save()

        issued_book.save()

        return redirect('booked_details')



def library_feedback(request):
    semail = request.session.get('email') 
    if not semail:
        return redirect('library_login')
    
    user = get_object_or_404(Library, email=semail)
    
    if request.method == 'POST':
        feedback_text = request.POST.get('feedback_text')
        rating = request.POST.get('rating')
        
        content_type = ContentType.objects.get_for_model(Library)
  
        Feedback.objects.create(
            content_type=content_type,  
            object_id=user.id,  
            name=user.name, 
            feedback_text=feedback_text,
            rating=rating,
        )
        
        return redirect('lfeedback_success')  
    
    return render(request, 'libfeedback.html', {'user': user})

def lfeedback_success(request):
    return render(request,'l_success.html')


def lib_contact(request):
    m = request.session.get('email')
    con = Library.objects.get(email=m)  
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')        
        obj = Library_contact(library_name=name, email=email, subject=subject, message=message)
        obj.save()        
        alert="<script>alert('Thank you for your response');window.location.href='/library_home/';</script>" 
        return HttpResponse(alert)   

    return render(request, 'libcontact.html', {'con': con})

def library_logout(request):
    if 'email' in request.session:
        del request.session['email']
    return redirect('main')  






# ......................Admin........................




from django.contrib.auth import authenticate, login as auth_login


def adminlogin(request):
    if request.method == 'POST':
        uname = request.POST.get('usr')
        pawd = request.POST.get('psw')
        user = authenticate(request, username=uname, password=pawd)
        if user is not None:
            auth_login(request, user)   
            return redirect('admin_home')
        else:
            return render(request, 'adlogin.html', {'error': 'Invalid username or password'})
    return render(request, 'adlogin.html')

def admin_home(request):
    # Get counts
    total_students = Student.objects.count()
    total_books = Book.objects.count()
    total_courses = Course.objects.count()
    active_members = Student.objects.filter(course__isnull=False).count() 
    context = {
        'total_students': total_students,
        'total_books': total_books,
        'total_courses': total_courses,
        'active_members': active_members
    }
    
    return render(request, 'admin.html', context)

def adlogout(request):
    request.session.flush
    return redirect(main)

def students_list(request):
    selected_department = request.GET.get('department')  # Get selected department from GET parameters

    # Get all departments for the filter dropdown
    departments = Department.objects.all()

    # If a department is selected, filter students by that department
    if selected_department:
        students = Student.objects.filter(department__id=selected_department)
    else:
        students = Student.objects.all()  # No filter, show all students

    context = {
        'students': students,
        'departments': departments,
        'selected_department': selected_department
    }

    return render(request, 'students_list.html', context)

def admanage(request):
    total_students = Student.objects.count()
    total_books = Book.objects.count()
    total_teacher = Teacher.objects.count()

    return render(request , 'admin_manage.html',{
         'total_students': total_students,
        'total_books': total_books,
        'total_teacher':total_teacher,
    })

def teacher_list(request):
    departments = Department.objects.all()
    department_filter = request.GET.get('department', None)
    if department_filter:
        teachers = Teacher.objects.filter(department_id=department_filter)
    else:
        teachers = Teacher.objects.all()

    if request.method == 'POST' and 'delete_teacher' in request.POST:
        teacher_id = request.POST.get('teacher_id')
        teacher = Teacher.objects.get(id=teacher_id)
        teacher.delete()
        return redirect('teacher_list')

    return render(request, 'teacher_list.html', {
        'teachers': teachers,
        'departments': departments,
        'selected_department': department_filter
    })


def adlibrary_list(request):
    libraries = Library.objects.all()

    if request.method == 'POST' and 'delete_library' in request.POST:
        library_id = request.POST.get('library_id')
        library = Library.objects.get(id=library_id)
        library.delete()
        return redirect('adlibrary_list')

    return render(request, 'library_list.html', {
        'libraries': libraries
    })

def admanage_books(request):
    if request.method == 'POST':
        book_name = request.POST.get('book_name')
        author = request.POST.get('author')
        quantity = request.POST.get('quantity')
        publication_year = request.POST.get('publication_year')
        department_id = request.POST.get('department')  
        image = request.FILES.get('image') 
        is_available = 'is_available' in request.POST  

        if department_id:
            try:
                department = Department.objects.get(id=department_id)
            except Department.DoesNotExist:
                department, created = Department.objects.get_or_create(name="General")
        else:
            department, created = Department.objects.get_or_create(name="General")

        new_book = Book(
            book_name=book_name,
            author=author,
            quantity=quantity,
            publication_year=publication_year,
            department=department,
            image=image,
            is_available=is_available
        )
        new_book.save()      
        return redirect('admanage_books') 
    departments = Department.objects.all()

    return render(request , 'adminmanagebooks.html',{'departments':departments})

def booklist_for_admin(request):
    departments = Department.objects.all()
    
    # Get the selected department from the query string
    selected_department = request.GET.get('department', None)
    
    # If a department is selected, filter books by that department
    if selected_department:
        books = Book.objects.filter(department__name=selected_department)
    else:
        books = Book.objects.all()
    
    total_books = books.count()
    return render(request, 'adbooklist.html', {
        'books': books,
        'total_books': total_books,
        'departments': departments,
        'selected_department': selected_department
    })

def adedit_book(request):
    if request.method == 'POST':
        book_id = request.POST['book_id']  
        book = get_object_or_404(Book, id=book_id)        
        book.book_name = request.POST['book_name']
        book.author = request.POST['author']
        book.quantity = request.POST['quantity']        
        department_id = request.POST['department']
        if department_id:
            book.department = get_object_or_404(Department, id=department_id)
        else:
            book.department = None         
        book.is_available = request.POST['is_available'] == 'True'       
        book.save()        
        return redirect('booklist_for_admin')
    return redirect('booklist_for_admin')

def addelete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    return redirect('booklist_for_admin')

def feedbacks_lists(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')

    feedback_data = []
    for feedback in feedbacks:
        content = feedback.content_object  
        content_type = feedback.content_type.model 
        feedback_data.append({
            'feedback': feedback,
            'content_type': content_type,
            'content': content
        })
    
    return render(request, 'adfeedback.html', {'feedback_data': feedback_data})

def admin_contact_view(request):
    # Retrieve all the contacts from the three models and order by created_at
    student_contacts = Student_contact.objects.all().order_by('-created_at')
    teacher_contacts = Teacher_contact.objects.all().order_by('-created_at')
    library_contacts = Library_contact.objects.all().order_by('-created_at')

    # Pass the contacts to the template, no need to combine into one list as we will handle them separately in the template
    return render(request, 'adcontacts.html', {
        'student_contacts': student_contacts,
        'teacher_contacts': teacher_contacts,
        'library_contacts': library_contacts,
    })
