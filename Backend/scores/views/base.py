"""首页视图"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import OperationalError
from django.db.models import Count, Case, When, IntegerField
import logging

from ..models import Student, Score
from .utils import handle_db_error

logger = logging.getLogger('scores')


def get_score_distribution(subject):
    """
    计算指定科目的成绩分布
    :param subject: 科目名称（chinese/math/english）
    :return: 包含五个等级成绩数量的字典
    """
    scores = Score.objects.all()
    return {
        '不及格': scores.filter(**{f'{subject}__lt': 60}).count(),
        '及格': scores.filter(**{f'{subject}__gte': 60, f'{subject}__lt': 70}).count(),
        '中等': scores.filter(**{f'{subject}__gte': 70, f'{subject}__lt': 80}).count(),
        '良好': scores.filter(**{f'{subject}__gte': 80, f'{subject}__lt': 90}).count(),
        '优秀': scores.filter(**{f'{subject}__gte': 90}).count(),
    }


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
        
        # 计算三科成绩分布
        chinese_dist = get_score_distribution('chinese')
        math_dist = get_score_distribution('math')
        english_dist = get_score_distribution('english')
        
    except OperationalError as e:
        logger.critical(f'首页数据加载失败: {e}')
        student_count = score_count = 0
        recent_scores = []
        chinese_dist = math_dist = english_dist = {'不及格': 0, '及格': 0, '中等': 0, '良好': 0, '优秀': 0}
        messages.warning(request, '部分数据加载失败')
    
    context = {
        'student_count': student_count,
        'score_count': score_count,
        'recent_scores': recent_scores,
        'chinese_dist': chinese_dist,
        'math_dist': math_dist,
        'english_dist': english_dist,
    }
    return render(request, 'scores/index.html', context)
