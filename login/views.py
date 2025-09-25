from django.shortcuts import render


# Create your views here.

def logout_view(request, account_id):
    name = '零件'
    return render(request, 'logout.html',context={'account_id':account_id,'name':name})
def login_view(request):
    # 普通变量
    name = '福田区图书馆'
    # 字典类型
    library = {'name':'福田图书馆', 'category':'免费'}
    # 列表
    librarys = [{'name':'石厦图书馆', 'category':'付费'},{'name':'沙尾图书馆', 'category':'免费'}]

    number = 2.86498481

    return render(request, 'login.html', context={'name': name, 'library': library, 'librarys': librarys, 'number': number})
