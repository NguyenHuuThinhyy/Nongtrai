from pathlib import Path
R=Path('.')
p=(R/'make_fast_story_voice.py').read_text(encoding='utf-8-sig')
clauses=[
('I came here looking for a little peace and a fresh start','Tôi đến đây, mong tìm chút bình yên và một khởi đầu mới'),
('I planted seeds, gathered golden harvests and cared for my animals, watching this quiet village slowly become my home','Tôi gieo hạt, thu hoạch, chăm đàn vật nuôi, nhìn ngôi làng nhỏ dần trở thành nhà của mình'),
('There were fish to catch, warm meals to cook and orders to deliver, every small task gave me another reason to stay','Câu cá, nấu những bữa ăn, giao từng đơn hàng, mỗi công việc nhỏ lại cho tôi một lý do để ở lại'),
('Then the mist arrived, the fields went silent, and something ancient woke beyond the trees','Rồi màn sương xuất hiện, cánh đồng im bặt, một thứ cổ xưa thức giấc sau hàng cây'),
('A towering golem emerged from the shadows, I reached for my sword, took a breath and stepped into its path','Golem khổng lồ hiện ra từ bóng tối, tôi cầm kiếm, hít một hơi rồi bước ra đối mặt'),
('I slipped past its fists, cut through the ice and struck back, faster, closer, one more hit, I had found my home here, and I was going to protect it','Tôi lách qua cú đấm, xuyên luồng băng rồi phản công, nhanh hơn, áp sát, thêm một đòn! Tôi đã tìm thấy ngôi nhà của mình và sẽ bảo vệ nơi này'),
('In Crop Harvest, grow your village, uncover its secrets and fight for the world you build, come find your courage and begin your own story','Trong Crop Harvest, xây ngôi làng, khám phá bí mật và chiến đấu vì thế giới của bạn, hãy bắt đầu câu chuyện của riêng mình')]
a=p.index('clauses=[');b=p.index('\nmarks=',a)
p=p[:a]+'clauses='+repr(clauses)+p[b:]
p=p.replace("'en-US-GuyNeural'","'en-US-AriaNeural'").replace("pitch='+0Hz'","pitch='+2Hz'")
p=p.replace('village-story-fast','village-story-female').replace('fast-phrase-','female-phrase-')
p=p.replace('Faster continuous village story','Female continuous village story').replace('One English male narration track','One English female narration track')
(R/'make_female_story_voice.py').write_text(p,encoding='utf-8')
p=(R/'tighten_fast_voice.py').read_text(encoding='utf-8-sig').replace('fast-phrase-','female-phrase-').replace('fast-tight-','female-tight-').replace('fast-final-','female-final-').replace('village-story-fast-en.wav','village-story-female-en.wav')
(R/'tighten_female_voice.py').write_text(p,encoding='utf-8')
