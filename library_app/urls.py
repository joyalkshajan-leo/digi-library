from django.urls import path
from . import views

urlpatterns = [

    path('',views.main,name='main'),    

# .....................................Student.............................................................................................
    path('student_login/',views.student_login,name='student_login'),   

    path('index/',views.index,name='index'),    
    path('student_register/',views.student_register,name='student_register'),    
    path('student_profile/',views.student_profile,name='student_profile'),   
    path('student_logout/',views.student_logout,name='student_logout'),   
    path('student_book_view/',views.student_book_view,name='student_book_view'),  
    path('book_cart/',views.book_cart,name='book_cart'),    
    path('add_to_cart/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove_from_cart/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('make_booking/', views.make_booking, name='make_booking'),
    path('order-history/', views.order_history, name='order_history'),
    path('student_feedback/', views.student_feedback, name='student_feedback'),
    path('feedback_success/', views.feedback_success, name='feedback_success'),
    path('st_contact/', views.st_contact, name='st_contact'),

# ......................................Teacher.............................................................................................
  
    path('teacher_home/',views.teacher_home,name='teacher_home'),   
    path('teacher_register/',views.teacher_register,name='teacher_register'),   
    path('teacher_login/',views.teacher_login,name='teacher_login'),   
    path('teacher_profile/',views.teacher_profile,name='teacher_profile'),   
    path('teacher_logout/',views.teacher_logout,name='teacher_logout'),   
    path('teacher_book_view/',views.teacher_book_view,name='teacher_book_view'),   
    path('teacher_cart/',views.teacher_cart,name='teacher_cart'),   
    path('tremove_from_cart/<int:cart_item_id>/', views.tremove_from_cart, name='tremove_from_cart'),
    path('tadd_to_cart/<int:book_id>/', views.tadd_to_cart, name='tadd_to_cart'),
    path('make_booking_teacher/', views.make_booking_teacher, name='make_booking_teacher'),
    path('teacher_order_history/', views.teacher_order_history, name='teacher_order_history'),
    path('teacher_feedback/', views.teacher_feedback, name='teacher_feedback'),
    path('tfeedback_success/', views.tfeedback_success, name='tfeedback_success'),
    path('tc_contact/', views.tc_contact, name='tc_contact'),

# .......................................Library..............................................................................................

    path('library_home/',views.library_home,name='library_home'),   
    path('library_register/',views.library_register,name='library_register'),   
    path('library_login/',views.library_login,name='library_login'), 
    path('manage_books/',views.manage_books,name='manage_books'),   
    path('add_books/',views.add_books,name='add_books'),   
    path('books_list/',views.books_list,name='books_list'),   
    path('edit_book/',views.edit_book,name='edit_book'),   
    path('delete_book/<int:book_id>/', views.delete_book, name='delete_book'),  
    path('booked_details/',views.booked_details,name='booked_details'),   
    path('mark_returned/<int:issued_book_id>/', views.mark_book_returned, name='mark_returned'),
    path('library_feedback/', views.library_feedback, name='library_feedback'),
    path('lfeedback_success/', views.lfeedback_success, name='lfeedback_success'),
    path('lib_contact/', views.lib_contact, name='lib_contact'),
    path('library_logout/', views.library_logout, name='library_logout'),


# ........................................Admin.................................................................................................

    path('admin_login/',views.adminlogin,name='adminlogin'),    
    path('admin_home/',views.admin_home,name='admin_home'),    
    path('adlogout/',views.adlogout,name='adlogout'),    
    path('students_list/',views.students_list,name='students_list'),    
    path('admanage/', views.admanage, name='admanage'),
    path('teachers_list/', views.teacher_list, name='teacher_list'),
    path('adlibrary_list/', views.adlibrary_list, name='adlibrary_list'),
    path('admanage_books/', views.admanage_books, name='admanage_books'),
    path('booklist_for_admin/', views.booklist_for_admin, name='booklist_for_admin'),
    path('adedit_book/',views.adedit_book,name='adedit_book'),   
    path('addelete_book/<int:book_id>/', views.addelete_book, name='addelete_book'),
    path('feedbacks_lists/',views.feedbacks_lists,name='feedbacks_lists'),   
    path('admin_contact_view/',views.admin_contact_view,name='admin_contact_view'),   

]