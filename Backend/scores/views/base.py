"""首页视图"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import OperationalError
import logging

from ..models import Student, Score
from .utils import handle_db_error

logger = logging.getLogger('scores')


def root_redirect(request):
    """根路径访问：已登录跳转 dashboard，未登录跳转 login"""
    if request.user.is_authenticated:
        return redirect('index')
    return redirect('login')


@login_required
@handle_db_error
def index(request):
    """后台首页概览"""
    try:
        student_count = Student.objects.count()
        score_count = Score.objects.count()
        recent_scores = Score.objects.select_related('student')[:5]
        
        # 计算各科目成绩分布
        subjects = ['chinese', 'math', 'english']
        grade_distribution = {}
        
        for subject in subjects:
            # 从数据库获取所有该科目的成绩
            scores = Score.objects.values_list(subject, flat=True)
            
            # 初始化各等级计数
            distribution = {
                'excellent': 0,  # 90分以上
                'good': 0,       # 80-89分
                'medium': 0,     # 70-79分
                'pass': 0,       # 60-69分
                'fail': 0        # 60分以下
            }
            
            for score in scores:
                if score >= 90:
                    distribution['excellent'] += 1
                elif score >= 80:
                    distribution['good'] += 1
                elif score >= 70:
                    distribution['medium'] += 1
                elif score >= 60:
                    distribution['pass'] += 1
                else:
                    distribution['fail'] += 1
            
            grade_distribution[subject] = distribution
            
    except OperationalError as e:
        logger.critical(f'首页数据加载失败: {e}')
        student_count = score_count = 0
        recent_scores = []
        grade_distribution = {}
        messages.warning(request, '部分数据加载失败')
    
    context = {
        'student_count': student_count,
        'score_count': score_count,
        'recent_scores': recent_scores,
        'grade_distribution': grade_distribution,
    }
    return render(request, 'scores/index.html', context)
