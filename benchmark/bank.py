"""Each line is one template family. | marks a candidate break, @ a slot."""
slots={
'n':'Minh Anh/Quang Huy/Ngọc Lan/Thanh Hà/Đức Minh/Thu Trang/Hoàng Nam/Khánh Linh/Bảo An/Hải Yến',
'p':'Hà Nội/Đà Nẵng/Cần Thơ/Hải Phòng/Nha Trang/Đà Lạt/Hạ Long/Bắc Ninh/Vũng Tàu/Quy Nhơn',
'm':'hai mươi nghìn/ba mươi nghìn/năm mươi nghìn/một trăm nghìn/hai trăm nghìn/ba trăm nghìn/năm trăm nghìn/một triệu/hai triệu/ba triệu',
't':'tám giờ sáng/chín giờ sáng/mười giờ sáng/mười một giờ trưa/hai giờ chiều/ba giờ chiều/bốn giờ chiều/năm giờ chiều/sáu giờ tối/bảy giờ tối',
'd':'ngày hai tháng tư/ngày ba tháng tư/ngày năm tháng tư/ngày sáu tháng tư/ngày bảy tháng tư/ngày tám tháng tư/ngày chín tháng tư/ngày mười tháng tư/ngày mười một tháng tư/ngày mười hai tháng tư',
'v':'gói cơ bản/gói nâng cao/gói gia đình/gói cá nhân/gói tiết kiệm/gói tiêu chuẩn/gói cao cấp/gói sinh viên/gói tháng/gói năm'}
templates="""问候 n Xin chào bạn @|tôi có thể giúp gì cho bạn?
问候 n Chào bạn @|cảm ơn bạn đã gọi đến tổng đài.
问候 n Rất vui được hỗ trợ bạn @|bạn cần tư vấn dịch vụ nào?
金额 m Tổng số tiền là @ đồng|bạn muốn thanh toán ngay không?
金额 m Bạn đã chuyển @ đồng|vui lòng kiểm tra biên lai.
金额 m Phí dịch vụ là @ đồng|bạn có đồng ý không?
金额 m Chúng tôi đã hoàn lại @ đồng|bạn vui lòng kiểm tra tài khoản.
专名 p Đơn hàng đã đến @|bạn có muốn đổi địa chỉ nhận hàng không?
专名 n Người nhận là @|thông tin này có đúng không?
专名 p Để tìm cửa hàng tại @|vui lòng nhập tên phường.
日期时间 t Lịch hẹn của bạn là lúc @|bạn có muốn đổi giờ không?
日期时间 d Đơn hàng sẽ đến vào @|xin chú ý điện thoại.
日期时间 t Sau @|hệ thống sẽ tự động cập nhật.
复合长句 v Sau khi bạn hoàn tất thủ tục đăng ký @ trên ứng dụng|chúng tôi sẽ gửi tin nhắn xác nhận đến số điện thoại của bạn.
复合长句 p Do số lượng đơn hàng tại @ tăng cao trong tuần này|thời gian giao hàng có thể kéo dài thêm một ngày.
复合长句 d Để đảm bảo yêu cầu của bạn được xử lý trước @|vui lòng gửi đầy đủ thông tin qua ứng dụng ngay hôm nay.
复合长句 m Theo thông tin giao dịch mà chúng tôi vừa kiểm tra trên hệ thống|khoản thanh toán @ đồng đã được ghi nhận thành công.
条件句 v Nếu bạn muốn gia hạn @|hãy nhấn phím một.
条件句 t Nếu bạn không thể đến lúc @|vui lòng đặt lại lịch.
条件句 p Nếu địa chỉ nhận hàng ở @|bạn sẽ được miễn phí vận chuyển.
列举 p Chúng tôi giao hàng đến @, Huế và Hội An|bạn chọn nơi nào?
列举 v Bạn có thể đổi, gia hạn hoặc hủy @|vui lòng chọn một mục.
列举 n Vui lòng kiểm tra tên người nhận @, địa chỉ và số điện thoại|sau đó nhấn xác nhận.
变量 v Bạn đã chọn @|vui lòng xác nhận.
变量 n Tài khoản của bạn @ đã được kích hoạt|xin mời đăng nhập.
变量 p Điểm nhận hàng của bạn là @|bạn có muốn thay đổi không?
标点扰动 m Bạn cần trả @ đồng|đúng không?
标点扰动 n Xin lỗi bạn @|tôi chưa nghe rõ.
复杂边界 d Nếu đến @ bạn vẫn chưa nhận được hàng|hãy gọi lại cho chúng tôi.
复杂边界 v Bạn muốn hủy yêu cầu đổi sang @|hay hủy cả dịch vụ?"""
def cases():
    for i,line in enumerate(templates.splitlines()):
        group,key,fmt=line.split(' ',2)
        for j,value in enumerate(slots[key].split('/')):
            l,r=fmt.replace('@',value).split('|')
            b=l+', '+r
            a=l+' '+r
            if group=='标点扰动':
                a=b.replace(value,value.replace(' ',', ',1))
            yield dict(id=f'VI-{i+1:02}-{j:02}',group=group,slot=value,kind=key,
                       split='test' if i==len(templates.splitlines())-1 or not templates.splitlines()[i+1].startswith(group+' ') else 'dev',
                       A=a,B=b,target=len(l.split()),source='template-silver-v1')

