import pytz
import datetime
import time

class TimeUtil:

    tz = pytz.timezone('Asia/Shanghai') #东八区
    
    def now_day_utc(self, format='%Y-%m-%d'):
        """return date format is "2015-06-26"
        """
        return self.now_time_utc(format)
        
    def now_hour_utc(self, format='%H'):
        """return time format is "00 ~ 23"
        """
        return self.now_time_utc(format)

    def now_min_utc(self, format='%M'):
        """return time format is "00 ~ 60"
        """
        return self.now_time_utc(format)
        
    def now_time_utc(self, format='%Y-%m-%d %H:%M:%S'):
        utc_now = datetime.datetime.utcnow()
        return utc_now.__format__(format)       
        
    def now_hour(self, format='%H'):
        """return time format is "00 ~ 23"
        """
        return self.now_time(format)

    def now_min(self, format='%M'):
        """return time format is "00 ~ 60"
        """
        return self.now_time(format)

    def now_time(self, format='%Y-%m-%d %H:%M:%S'):
        return time.strftime(format, time.localtime())
    
        
    def get_dif_day_utc(self, format='%Y-%m-%d', hour=-1):
        """return different day by hour,format is "2015-06-26"
        """
        return self.get_dif_time_utc(hour, format)
        
    def get_dif_hour_utc(self, format='%H', hour=-1):
        """return different hour by hour,format is "00 ~ 23"
        """
        return self.get_dif_time_utc(hour, format)
    
    def get_dif_time_utc(self, hour, format='%Y-%m-%d %H:%M:%S', minute=0):
        dt = self.now_time_utc()
        d1 = datetime.datetime.strptime(dt, '%Y-%m-%d %H:%M:%S')
        d3 = d1 + datetime.timedelta(hours=hour,minutes=minute)
        return d3.__format__(format)
    
    def get_dif_day(self, format='%Y-%m-%d', hour=-1):
        """return different day by hour,format is "2015-06-26"
        """
        return self.get_dif_time(hour, format)
        
    def get_dif_hour(self, format='%H', hour=-1):
        """return different hour by hour,format is "00 ~ 23"
        """
        return self.get_dif_time(hour, format)
    
    def get_dif_time(self, hour, format='%Y-%m-%d %H:%M:%S', minute=0):
        dt = self.now_time()
        d1 = datetime.datetime.strptime(dt, '%Y-%m-%d %H:%M:%S')
        d3 = d1 + datetime.timedelta(hours=hour,minutes=minute)
        return d3.__format__(format)

    def str2timestamp(self,str,format='%Y-%m-%d %H:%M:%S'):
        try:
            if str:
                return time.mktime(time.strptime(str,format))
            else:
                return None
        except:
            return None

    def timestamp2str(self,timestamp,format='%Y-%m-%d %H:%M:%S'):
        try:
            if timestamp:
                return time.strftime(format,time.localtime(timestamp))
            else:
                return None
        except:
            return None

    def get_dif_time_str(self, datastr, hour, format='%Y-%m-%d %H:%M:%S', minute=0):
        d1 = datetime.datetime.strptime(datastr, '%Y-%m-%d %H:%M:%S')
        d3 = d1 + datetime.timedelta(hours=hour,minutes=minute)
        return d3.__format__(format)

    def get_timestamp(self):
        """
        获取当前时间戳
        """
        now_time = datetime.datetime.now()
        return int(time.mktime(now_time.timetuple()))
    
    @classmethod
    def now_day(self):
        """return date format is "2015-06-26"
        """
        return datetime.datetime.fromtimestamp(int(time.time()),self.tz).date()
    
    @classmethod
    def get_last_date(self):
        """return the last date
        """
        return self.now_day() + datetime.timedelta(days=-1)
    
    @classmethod
    def get_week_date(self,format=None):
        """return the week start date and end date.
        """
        week_start_date = self.now_day() - datetime.timedelta(days=self.now_day().weekday())
        week_end_date = week_start_date + datetime.timedelta(days=7)
        if format:
            return week_start_date.__format__(format), week_end_date.__format__(format)
        return week_start_date, week_end_date
    
    @classmethod
    def get_month_date(self,format=None):
        """return the month start date and end date.
        """
        month_start_date = datetime.datetime(self.now_day().year, self.now_day().month, 1).date()
        month_end_date = datetime.datetime(self.now_day().year, self.now_day().month+1, 1).date()
        if format:
            return month_start_date.__format__(format), month_end_date.__format__(format)
        return month_start_date, month_end_date

        
if __name__ == "__main__":
    a = TimeUtil()
    print(a.now_time())
    print(a.now_day())
    print(a.now_hour())
    print(a.now_min())
    print(a.now_day_utc())
    print(a.now_hour_utc())
    print(a.get_dif_day_utc())
    print(a.get_dif_hour_utc())
    print(a.get_dif_time(hour=0,minute=-10,format='%Y-%m-%d'))
    print(a.get_dif_time(hour=0,minute=-10,format='%Y-%m-%d %H:%M:00'))
    print(a.now_time(format='%Y-%m-%d %H:%M:00'))
    print(a.str2timestamp('2016-12-14 04:45:52'))
    print(a.timestamp2str(1481661952))
    print(a.get_dif_time_str('2018-04-12 14:44:00',-24))
    print('---------------------')
    #将当前时间转为1970年1月1日到当前时间的秒数
    print(a.get_timestamp())
    # 获取小时
    print(a.now_hour())
    # 获取日期
    print(a.now_day())
    print(a.get_last_day())
    print(a.get_week_date())
    print(a.get_month_date())

